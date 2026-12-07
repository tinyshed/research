//! What the reads of issues #123 to #126 cost, on a store this program
//! writes: 438,000 log lines of 30 days in one stream, and 1,424 counters of
//! a sample every five minutes for 17 days.
//!
//! `walk-bench write <dir>` writes the store and packs it.
//! `walk-bench read <dir> <passes>` times each read, a line a read: its
//! least and its median time, how many times it ran, how many pages it took
//! and what it answered, so that two builds' answers can be held together.
//! `walk-bench ingest <dir> <passes>` times two ingests into a store of
//! their own each: one series' history of 90,000 samples, and 98,000 samples
//! of six series.
//! A fourth argument runs the reads whose label holds it alone.
use std::time::{Duration, Instant, SystemTime};

use serde_json::json;
use tinystore::metrics::{Op, Query, Series};
use tinystore::records::{Aggregate, Level, List, NewEvent};
use tinystore::{Options, Store};

const LINES: u64 = 438_000;
const LINES_SPAN: u64 = 30 * 86_400;
const PATHS: u64 = 6_612;
const SERIES: u64 = 1_424;
const DOMAINS: u64 = 424;
const DAYS: u64 = 17;
const EVERY: u64 = 300;
/// A read is run until its passes are made or it has run this long, three
/// times at least: a walk of 16 s is not run 31 times.
const PATIENCE: Duration = Duration::from_secs(20);

type Failed = Box<dyn std::error::Error>;

fn main() -> Result<(), Failed> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let (command, dir) = (args.first().map(String::as_str), args.get(1).ok_or("walk-bench <command> <dir>")?);
    let passes: usize = args.get(2).map_or(Ok(15), |passes| passes.parse())?;
    match command {
        Some("write") => write(dir),
        Some("read") => read(dir, passes),
        Some("ingest") => ingest(dir, passes),
        _ => Err("walk-bench write|read|ingest <dir> [passes]".into()),
    }
}

/// A xorshift, so that every run writes the same store but for its times.
struct Random(u64);

impl Random {
    fn next(&mut self) -> u64 {
        self.0 ^= self.0 << 13;
        self.0 ^= self.0 >> 7;
        self.0 ^= self.0 << 17;
        self.0
    }
}

fn at(seconds: u64) -> SystemTime {
    SystemTime::UNIX_EPOCH + Duration::from_secs(seconds)
}

fn write(dir: &str) -> Result<(), Failed> {
    std::fs::create_dir_all(dir)?;
    // a whole hour, so that every run cuts its blocks alike
    let end = SystemTime::now().duration_since(SystemTime::UNIX_EPOCH)?.as_secs() / 3600 * 3600;
    std::fs::write(format!("{dir}/end"), end.to_string())?;
    let store = Store::open(format!("{dir}/store"), Options { background: false, ..Options::default() })?;
    let started = Instant::now();
    write_lines(&store, end)?;
    println!("wrote {LINES} lines in {:.1} s", started.elapsed().as_secs_f64());
    let started = Instant::now();
    write_counters(&store, end)?;
    println!("wrote {} samples in {:.1} s", SERIES * DAYS * 86_400 / EVERY, started.elapsed().as_secs_f64());
    store.close()?;
    Ok(())
}

fn write_lines(store: &Store, end: u64) -> Result<(), Failed> {
    let api = store.events("api").keep(Duration::from_secs(LINES_SPAN + 86_400)).open()?;
    let mut random = Random(0x9E37_79B9_7F4A_7C15);
    let first = end - LINES_SPAN;
    let methods = ["GET", "GET", "GET", "POST", "POST", "PUT", "PATCH", "DELETE"];
    let statuses = [200, 200, 200, 200, 201, 204, 304, 400, 401, 403, 404, 500];
    let mut batch = Vec::with_capacity(1000);
    for line in 0..LINES {
        let drawn = random.next();
        // a few paths take most of the calls, as a real log's do
        let skewed = (drawn % 1000) * (drawn / 1000 % 1000) / 1000;
        let path = format!("/api/v1/courses/{}/items", skewed * PATHS / 1000 + drawn % 7 % (PATHS / 1000));
        let method = methods[(drawn >> 20) as usize % methods.len()];
        let status = statuses[(drawn >> 24) as usize % statuses.len()];
        let level = match drawn >> 32 & 127 {
            0 => Level::ERROR,
            1..=6 => Level::WARN,
            _ => Level::INFO,
        };
        let fields = json!({
            "method": method,
            "path": path,
            "status": status,
            "ms": (drawn >> 40) % 900,
            "userId": (drawn >> 12) % 20_000,
        });
        let event = NewEvent::new("call")
            .at(at(first + line * LINES_SPAN / LINES))
            .level(level)
            .message(&format!("{method} {path} {status}"))
            .fields(&fields);
        batch.push(event);
        if batch.len() == 1000 {
            api.append_all(batch.drain(..))?;
        }
    }
    api.append_all(batch.drain(..))?;
    loop {
        let kept = tinystore::records::maintain(store)?;
        if kept.packed == 0 && kept.merged == 0 {
            return Ok(());
        }
    }
}

/// A counter of bytes for each domain on three nodes, and 152 more of the
/// first node's with another protocol: 1,272 pairs of a domain and a node.
fn counter(series: u64) -> Series {
    let (domain, node, protocol) = match series {
        0..1272 => (series % DOMAINS, series / DOMAINS, "tcp"),
        _ => (series - 1272, 0, "udp"),
    };
    Series::counter("bytes_down_total")
        .label("domain", format!("domain{domain}.example"))
        .label("node", format!("node{node}"))
        .label("category", format!("category{}", domain % 8))
        .label("protocol", protocol)
}

fn write_counters(store: &Store, end: u64) -> Result<(), Failed> {
    let metrics = store.metrics()?;
    let mut random = Random(0xD1B5_4A32_D192_ED03);
    let first = end - DAYS * 86_400;
    let mut totals = vec![0u64; SERIES as usize];
    for day in 0..DAYS {
        // 82,080 samples a call, under an ingest's 100,000
        for some in (0..SERIES).collect::<Vec<_>>().chunks(285) {
            let mut batch = Vec::with_capacity(some.len());
            for &series in some {
                let mut one = counter(series);
                for sample in day * 86_400 / EVERY..(day + 1) * 86_400 / EVERY {
                    totals[series as usize] += random.next() % 5_000_000;
                    one = one.sample(at(first + sample * EVERY + series % EVERY), totals[series as usize] as f64);
                }
                batch.push(one);
            }
            metrics.ingest(&batch)?;
        }
        while tinystore::metrics::maintain(store)?.packed > 0 {}
    }
    Ok(())
}

/// What a read took and gave: its pages, and a line that says its answer.
struct Read {
    pages: usize,
    answer: String,
}

fn timed(label: &str, passes: usize, run: &dyn Fn() -> Result<Read, tinystore::Error>) {
    // a fourth argument runs the reads whose label holds it alone
    if std::env::args().nth(4).is_some_and(|only| !label.contains(&only)) {
        return;
    }
    let began = Instant::now();
    let mut took = Vec::new();
    let mut last = run();
    while took.len() < passes && (took.len() < 3 || began.elapsed() < PATIENCE) {
        let started = Instant::now();
        last = run();
        took.push(started.elapsed().as_secs_f64() * 1e3);
    }
    took.sort_by(f64::total_cmp);
    let (least, median, runs) = (took[0], took[took.len() / 2], took.len());
    match last {
        Ok(read) => println!("{label:46} {least:10.2} {median:10.2} ms  {runs:2} runs  {:3} pages  {}", read.pages, read.answer),
        Err(error) => {
            let said: String = error.to_string().chars().take(90).collect();
            println!("{label:46} {least:10.2} {median:10.2} ms  {runs:2} runs  ERROR {said}");
        }
    }
}

fn read(dir: &str, passes: usize) -> Result<(), Failed> {
    let end: u64 = std::fs::read_to_string(format!("{dir}/end"))?.trim().parse()?;
    let store = Store::open(format!("{dir}/store"), Options { background: false, ..Options::default() })?;
    read_lines(&store, end, passes)?;
    read_counters(&store, end, passes)?;
    store.close()?;
    Ok(())
}

fn read_lines(store: &Store, end: u64, passes: usize) -> Result<(), Failed> {
    let api = store.events("api").open()?;
    let all = || api.list().from(at(end - LINES_SPAN)).to(at(end + 1));
    let day = || api.list().from(at(end - 86_400)).to(at(end + 1));
    let hour = Duration::from_secs(3600);
    let rows = |list: List, aggregate: Aggregate| {
        let rows = list.aggregate(&aggregate)?;
        let answer = format!("{} rows of {} lines", rows.len(), rows.iter().map(|row| row.count).sum::<u64>());
        Ok(Read { pages: 1, answer })
    };
    let count = |list: List| Ok(Read { pages: 1, answer: format!("{} lines", list.count()?) });
    timed("lines: count", passes, &|| count(all()));
    timed("lines: count, warn and worse", passes, &|| count(all().min_level(Level::WARN)));
    timed("lines: aggregate by the hour", passes, &|| rows(all(), Aggregate::new().every(hour)));
    timed("lines: aggregate by level", passes, &|| rows(all(), Aggregate::new().by(["level"])));
    timed("lines: aggregate by status, by the hour", passes, &|| rows(all(), Aggregate::new().by(["status"]).every(hour)));
    timed("lines: aggregate by path", passes, &|| rows(all(), Aggregate::new().by(["path"])));
    timed("lines: aggregate of ms by method", passes, &|| rows(all(), Aggregate::new().by(["method"]).stats(["ms"])));
    timed("lines: top path", passes, &|| {
        let top = all().top("path")?;
        Ok(Read { pages: 1, answer: format!("{} values, the first of {} lines", top.len(), top[0].count) })
    });
    timed("lines: a day by the second, filled", passes, &|| {
        rows(day(), Aggregate::new().every(Duration::from_secs(1)).fill())
    });
    Ok(())
}

/// A counter's increase walked to its end, a page after another.
fn walked(query: &Query) -> Result<Read, tinystore::Error> {
    walked_of(query, Op::Increase)
}

fn walked_of(query: &Query, op: Op) -> Result<Read, tinystore::Error> {
    let (mut pages, mut groups, mut buckets, mut total) = (0, 0, 0usize, 0.0f64);
    let mut after: Option<String> = None;
    loop {
        let asked = match &after {
            Some(next) => query.clone().after(next),
            None => query.clone(),
        };
        let page = asked.aggregate(op.clone())?;
        pages += 1;
        for group in &page.groups {
            groups += usize::from(!group.more);
            buckets += group.buckets.len();
            total += group.buckets.iter().filter_map(|bucket| bucket.value.exact()).sum::<f64>();
        }
        match page.next {
            Some(next) => after = Some(next),
            None => break,
        }
    }
    Ok(Read { pages, answer: format!("{groups} groups, {buckets} buckets, {total:.0} in all") })
}

fn read_counters(store: &Store, end: u64, passes: usize) -> Result<(), Failed> {
    let metrics = store.metrics()?;
    let hour = Duration::from_secs(3600);
    let days = |days: u64| metrics.query().name("bytes_down_total").from(at(end - days * 86_400)).to(at(end)).every(hour);
    let both = ["domain", "node"];
    timed("counters: 17 days, one group, limit 1000", passes, &|| walked(&days(DAYS).limit(1000)));
    timed("counters: 17 days by category, limit 1000", passes, &|| walked(&days(DAYS).by(&["category"]).limit(1000)));
    timed("counters: 17 days by domain and node, limit 1000", passes, &|| walked(&days(DAYS).by(&both).limit(1000)));
    timed("counters: 17 days, one group, no limit", passes, &|| walked(&days(DAYS)));
    timed("counters: 17 days by category, no limit", passes, &|| walked(&days(DAYS).by(&["category"])));
    timed("counters: 17 days by domain and node, no limit", passes, &|| walked(&days(DAYS).by(&both)));
    // 576 series, within what one call of 0.13 read: a dashboard's chart
    let node = |days_: u64| days(days_).filter("node", "node0");
    timed("counters: a day of one node, by category", passes, &|| walked(&node(1).by(&["category"])));
    // a count steps from no sample before its bucket, so it decodes no block where an increase decodes one
    timed("counters: a day of one node, its samples counted", passes, &|| walked_of(&node(1).by(&["category"]), Op::Count));
    timed("counters: an hour of one node, by category", passes, &|| {
        walked(&metrics.query().name("bytes_down_total").from(at(end - 3600)).to(at(end)).filter("node", "node0").by(&["category"]))
    });
    timed("counters: 17 days of one node, limit 1000", passes, &|| walked(&node(DAYS).limit(1000)));
    // the samples themselves, the newest of each series and a comparison: 0.13 held each to a thousand series
    // and a million samples a call
    let raw = |days: u64| metrics.query().name("bytes_down_total").from(at(end - days * 86_400)).to(at(end));
    let samples = |query: &Query| -> Result<Read, tinystore::Error> {
        let page = query.clone().read()?;
        let count: usize = page.series.iter().map(|series| series.samples().len()).sum();
        Ok(Read { pages: 1, answer: format!("{} series, {count} samples", page.series.len()) })
    };
    timed("samples: a day of one node", passes, &|| samples(&raw(1).filter("node", "node0")));
    timed("samples: 17 days of one node", passes, &|| samples(&raw(DAYS).filter("node", "node0")));
    timed("samples: the newest of every series", passes, &|| {
        Ok(Read { pages: 1, answer: format!("{} series", raw(1).latest()?.len()) })
    });
    timed("samples: the last hour against a week of them", passes, &|| {
        let named = metrics.query().name("bytes_down_total");
        let compared = named.compare(Op::Increase, hour).against(Duration::from_secs(7 * 86_400)).run()?;
        Ok(Read { pages: 1, answer: format!("{:?} against {:?}, {} windows", compared.value, compared.usual, compared.windows) })
    });
    Ok(())
}

fn ingest(dir: &str, passes: usize) -> Result<(), Failed> {
    let end = SystemTime::now().duration_since(SystemTime::UNIX_EPOCH)?.as_secs() / 3600 * 3600;
    let history = |count: u64, every: u64, host: u64| {
        let mut one = Series::gauge("temperature").label("host", format!("host{host}"));
        let first = end - count * every;
        for sample in 0..count {
            one = one.sample(at(first + sample * every), ((sample * 7 + host) % 400) as f64 / 8.0);
        }
        one
    };
    let batches = [
        ("ingest: one series' 90,000 samples, one call", vec![history(90_000, 3, 0)]),
        ("ingest: six series' 98,000 samples, one call", (0..6).map(|host| history(16_333, 5, host)).collect()),
    ];
    let fresh = std::cell::Cell::new(0);
    for (label, batch) in &batches {
        timed(label, passes, &|| {
            fresh.set(fresh.get() + 1);
            let path = format!("{dir}/ingest-{}", fresh.get());
            let store = Store::open(&path, Options { background: false, ..Options::default() })?;
            let written = store.metrics()?.ingest(batch);
            store.close()?;
            std::fs::remove_dir_all(&path).ok();
            written?;
            Ok(Read { pages: 1, answer: format!("{} samples", batch.iter().map(|one| one.samples().len()).sum::<usize>()) })
        });
    }
    Ok(())
}
