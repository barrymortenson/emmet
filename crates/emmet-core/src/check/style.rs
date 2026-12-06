// SPDX-License-Identifier: AGPL-3.0-or-later
//! Style measures (session E1, D-57): how close a build is to what current figure-scale sets do
//! (`docs/spec/expert-style.md`). They're numbers in the validation's `style` block, not findings: E5 turns some into
//! warnings. Every measure reads the same prepared model the rules do.
//!
//! - Exposed studs: a stud facing up that nothing mates with and no part's body covers, on a part the model hasn't
//!   marked studded (`m.studded`, a truck bed, a roof to stand on) or ground (a baseplate, `m.ground`).
//! - The shaping share: parts that shape an outline or smooth a face (curved and inverted slopes, wedges, tiles, round
//!   parts, side-stud parts, brackets, clips, bars, hinges, panels, arches, mudguards, windscreens).
//! - The basic share: plain bricks and plates, named by their size alone ("Brick 1 x 6", "Plate 2 x 6").
//! - The newer share: parts first used in a set in 2010 or later (the 2 x 2 curved slope, 2014), from the parts data
//!   pack: how much of the build is the parts current sets are made of.
//! - The dated share: parts last used in a set in 2010 or earlier, from the pack.
//!   Both are unknown (null) without a pack, when the pack knows none of the parts, or when the pack can't be read: a
//!   style measure never fails the validation it rides in.
//! - The footprint: the model's width and length in studs (width the shorter) and its height in plates, over the
//!   parts the index knows.
//!
//! Session E5 (D-60) turns four into warnings, with hints that name the technique to use. Three are for vehicles (a
//! System-built model of [`MIN_PARTS`] or more with a wheel or a tire and no baseplate): `exposed_studs` (more than
//! [`EXPOSED_BAR`] per 100 parts), `basic_parts` (a shaping share under [`SHAPING_BAR`]), and `out_of_class` (a length
//! outside its width class's range, the vehicles guide's table). One is for any model: `dated_part`, a part no set has
//! used after 2010 when current sets use an alternate of it. The bar is a vehicle's, measured against current sets; a
//! building's studs and plain walls are another matter, and a technique's example is too small to measure.

use std::collections::HashSet;

use glam::DVec3;
use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use super::connectors::{Gender, Kind};
use super::{Model, Options, Raw, Rule};
use crate::envelope::Result;
use crate::index::Index;
use crate::parts_data::PartsData;

/// A part whose last set year is before this is dated (last used in 2010 or earlier).
pub const DATED_BEFORE: u16 = 2011;
/// A part whose first set year is this or later is newer.
pub const NEWER_FROM: u16 = 2010;

/// LDraw's up is −Y.
const UP: DVec3 = DVec3::new(0.0, -1.0, 0.0);
/// A stud's radius and height in LDU (6 and 4); a cylinder within these counts as a stud.
const STUD_RADIUS: (f64, f64) = (5.5, 6.5);
const STUD_LEN: f64 = 4.5;
/// How far above a stud's tip another part's body covers it.
const COVER: f64 = 2.0;
/// How far a connection's seat may be from a stud and still be that stud's.
const SEAT: f64 = 1.5;

/// The validation's `style` block.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize, JsonSchema)]
pub struct Style {
    /// Placements with a known part.
    pub parts: usize,
    /// Studs facing up that nothing mates with or covers, outside studded and ground parts.
    pub exposed_studs: usize,
    /// `exposed_studs` per 100 parts, to one decimal.
    pub exposed_per_100: f64,
    /// Parts that shape an outline or smooth a face, as a share of `parts` (0 to 1, two decimals).
    pub shaping: f64,
    /// Plain bricks and plates, as a share of `parts`.
    pub basic: f64,
    /// Parts first used in a set in 2010 or later, as a share of the parts the pack knows; null when unknown (no
    /// pack, a pack that knows none of the parts, or one that can't be read).
    pub newer: Option<f64>,
    /// Parts last used in a set in 2010 or earlier, as a share of the parts the pack knows; null when unknown.
    pub dated: Option<f64>,
    pub footprint: Footprint,
}

/// The model's size over the parts the index knows, to one decimal.
#[derive(Debug, Clone, Copy, PartialEq, Default, Serialize, Deserialize, JsonSchema)]
pub struct Footprint {
    /// The shorter side, in studs.
    pub width: f64,
    /// The longer side, in studs.
    pub length: f64,
    /// In plates.
    pub height: f64,
}

/// The fewest parts a model has before the style warnings measure it: a whole vehicle, not a technique's example.
pub const MIN_PARTS: usize = 60;
/// The most exposed studs per 100 parts a vehicle shows before `exposed_studs` warns: a current City vehicle shows
/// studs on its bed or deck (marked `m.studded`) and few elsewhere; E1's baseline builds showed 53 to 66.
pub const EXPOSED_BAR: f64 = 25.0;
/// The shaping share under which `basic_parts` warns on a vehicle: a current set's is about half or more; E1's
/// baseline builds were 36 to 45 %.
pub const SHAPING_BAR: f64 = 0.5;
/// The vehicles guide's width classes at figure scale: (widest footprint for the class, its name, its length range).
/// A footprint is a little wider than the body (mirrors, wheels), so each class takes up to 1.5 studs more.
const CLASSES: [(f64, &str, f64, f64); 3] = [
    (5.5, "a 4-wide", 10.0, 18.0),
    (7.5, "a 6-wide", 14.0, 22.0),
    (9.5, "an 8-wide", 18.0, 22.0),
];

/// Whether a part with these first and last set years is newer, and whether it's dated.
pub fn years_class([first, last]: [u16; 2]) -> (bool, bool) {
    (first >= NEWER_FROM, last < DATED_BEFORE)
}

/// Whether a part, by its index name and category, shapes an outline or smooths a face.
pub fn shaping(name: &str, category: &str) -> bool {
    const CATEGORIES: &[&str] = &[
        "Slope",
        "Wedge",
        "Tile",
        "Bracket",
        "Hinge",
        "Bar",
        "Panel",
        "Arch",
        "Windscreen",
        "Cylinder",
        "Cone",
        "Dish",
    ];
    const WORDS: &[&str] = &[
        "Curved", "Inverted", "Round", "Wedge", "Bracket", "Hinge", "Clip", "Stud on", "Studs on", "Mudguard",
        "Macaroni", "Arch", "Grille", "Tile",
    ];
    CATEGORIES.contains(&category) || WORDS.iter().any(|w| name.contains(w))
}

/// Whether a part is a plain brick or plate: its name is its size alone ("Brick 1 x 6", "Plate 2 x 6", "Brick 1 x 2 x
/// 5").
pub fn basic(name: &str) -> bool {
    let rest = name
        .strip_prefix("Brick ")
        .or_else(|| name.strip_prefix("Plate "))
        .unwrap_or("");
    let dims: Vec<&str> = rest.split(" x ").collect();
    (2..=3).contains(&dims.len())
        && dims
            .iter()
            .all(|d| !d.is_empty() && d.chars().all(|c| c.is_ascii_digit()))
}

fn round2(x: f64) -> f64 {
    (x * 100.0).round() / 100.0
}

/// A share of the parts the pack knows: unknown when it knows none.
fn of_pack(k: usize, known: usize) -> Option<f64> {
    (known > 0).then(|| round2(k as f64 / known as f64))
}

pub(super) fn measure(m: &Model, index: &Index, pack: Option<&PartsData>, options: &Options, ground: &[bool]) -> Style {
    let known: Vec<usize> = (0..m.placed.len()).filter(|&i| m.kind(i).is_some()).collect();
    let n = known.len();
    let share = |k: usize| if n == 0 { 0.0 } else { round2(k as f64 / n as f64) };

    let exposed: usize = exposed_by_part(m, options, ground).values().sum();

    let mut shaped = 0;
    let mut plain = 0;
    let mut dated = 0;
    let mut newer = 0;
    let mut in_pack = 0;
    let mut years_of = std::collections::HashMap::<&str, Option<[u16; 2]>>::new();
    // A pack that can't be read makes the newer and dated shares unknown, never the validation an error.
    let mut pack = pack;
    for &i in &known {
        let k = m.kind(i).expect("known");
        if shaping(&k.name, &k.category) {
            shaped += 1;
        }
        if basic(&k.name) {
            plain += 1;
        }
        if let Some(p) = pack {
            let part = m.placed[i].p.part.as_str();
            let years = match years_of.get(part) {
                Some(y) => *y,
                None => match p.set_years(index, part) {
                    Ok(y) => {
                        years_of.insert(part, y);
                        y
                    }
                    Err(_) => {
                        pack = None;
                        continue;
                    }
                },
            };
            if let Some(y) = years {
                in_pack += 1;
                let (is_newer, is_dated) = years_class(y);
                newer += usize::from(is_newer);
                dated += usize::from(is_dated);
            }
        }
    }

    let (lo, hi) = known.iter().filter_map(|&i| m.boxes[i].as_ref()).fold(
        (DVec3::splat(f64::INFINITY), DVec3::splat(f64::NEG_INFINITY)),
        |(lo, hi), b| (lo.min(b.min), hi.max(b.max)),
    );
    let footprint = if !lo.is_finite() {
        Footprint::default()
    } else {
        let (x, z) = ((hi.x - lo.x) / 20.0, (hi.z - lo.z) / 20.0);
        let r1 = |v: f64| (v * 10.0).round() / 10.0;
        Footprint {
            width: r1(x.min(z)),
            length: r1(x.max(z)),
            height: r1((hi.y - lo.y) / 8.0),
        }
    };

    Style {
        parts: n,
        exposed_studs: exposed,
        exposed_per_100: if n == 0 {
            0.0
        } else {
            (exposed as f64 * 1000.0 / n as f64).round() / 10.0
        },
        shaping: share(shaped),
        basic: share(plain),
        newer: pack.and_then(|_| of_pack(newer, in_pack)),
        dated: pack.and_then(|_| of_pack(dated, in_pack)),
        footprint,
    }
}

/// Each part's exposed studs (see the module doc), by placement index; parts with none are left out.
fn exposed_by_part(m: &Model, options: &Options, ground: &[bool]) -> std::collections::HashMap<usize, usize> {
    let studded: HashSet<&str> = options.studded.iter().map(String::as_str).collect();
    let mut out = std::collections::HashMap::new();
    for c in &m.conns {
        let i = c.part;
        if ground[i] || studded.contains(m.placed[i].p.id.as_str()) || !is_up_stud(&c.c) {
            continue;
        }
        let base = c.c.pos;
        let tip = base + c.c.axis * c.c.len();
        if mated(m, i, base, tip) || covered(m, i, tip + UP * COVER) {
            continue;
        }
        *out.entry(i).or_insert(0) += 1;
    }
    out
}

/// Whether the model is a vehicle the style warnings measure: [`MIN_PARTS`] or more, a wheel or a tire, no baseplate,
/// and built in System bricks (Technic parts under a third: a Technic display bike or car isn't held to a City set's
/// studs and shaping).
fn is_vehicle(m: &Model, style: &Style) -> bool {
    let has = |cat: &str| (0..m.placed.len()).any(|i| m.kind(i).is_some_and(|k| k.category == cat));
    let technic = (0..m.placed.len())
        .filter(|&i| m.kind(i).is_some_and(|k| k.category.starts_with("Technic")))
        .count();
    style.parts >= MIN_PARTS && (has("Wheel") || has("Tyre")) && !has("Baseplate") && technic * 3 < style.parts
}

/// The style warnings (session E5, D-60): see the module doc.
pub(super) fn findings(
    m: &Model,
    index: &Index,
    pack: Option<&PartsData>,
    options: &Options,
    ground: &[bool],
    style: &Style,
    on: &dyn Fn(Rule) -> bool,
) -> Result<Vec<Raw>> {
    let mut out = Vec::new();
    let center = |parts: &[usize]| -> [f64; 3] {
        let b = parts
            .iter()
            .filter_map(|&i| m.boxes[i].as_ref())
            .fold(None::<(DVec3, DVec3)>, |acc, b| {
                Some(acc.map_or((b.min, b.max), |(lo, hi)| (lo.min(b.min), hi.max(b.max))))
            });
        b.map_or([0.0; 3], |(lo, hi)| ((lo + hi) / 2.0).to_array())
    };
    let pct = |x: f64| format!("{:.0} %", x * 100.0);
    if is_vehicle(m, style) {
        if on(Rule::ExposedStuds) && style.exposed_per_100 > EXPOSED_BAR {
            let mut by: Vec<(usize, usize)> = exposed_by_part(m, options, ground).into_iter().collect();
            by.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
            let parts: Vec<usize> = by.iter().take(8).map(|&(i, _)| i).collect();
            out.push(Raw::new(
                Rule::ExposedStuds,
                parts.clone(),
                center(&parts),
                format!(
                    "{} studs show on the vehicle ({} per 100 parts); a current set's shows {} or fewer per 100, on \
                     its bed or deck. These parts show the most.",
                    style.exposed_studs, style.exposed_per_100, EXPOSED_BAR
                ),
                "Cover them: tiles on tops (curved_slope_hood for the hood, rounded_cab_roof), smooth_side_stripe or \
                 tiles on side studs for the sides. Mark a bed or deck that shows studs on purpose with m.studded."
                    .into(),
            ));
        }
        if on(Rule::BasicParts) && style.shaping < SHAPING_BAR {
            let plain: Vec<usize> = (0..m.placed.len())
                .filter(|&i| m.kind(i).is_some_and(|k| basic(&k.name)))
                .take(8)
                .collect();
            out.push(Raw::new(
                Rule::BasicParts,
                plain.clone(),
                center(&plain),
                format!(
                    "Shaping parts are {} of the vehicle and plain bricks and plates {}; a current set's vehicle is \
                     about half shaping parts. Some of the plain ones are listed.",
                    pct(style.shaping),
                    pct(style.basic)
                ),
                "Shape it: curved_slope_hood, inverted_curve_chin, mudguard_wheel_arch, rounded_cab_roof, \
                 rounded_tail, sill_cheese_rocker (guide vehicles has the rest)."
                    .into(),
            ));
        }
        if on(Rule::OutOfClass) {
            let f = style.footprint;
            if let Some(&(_, class, lo, hi)) = CLASSES.iter().find(|c| f.width <= c.0)
                && (f.length < lo || f.length > hi)
            {
                out.push(Raw::new(
                    Rule::OutOfClass,
                    Vec::new(),
                    [0.0; 3],
                    format!(
                        "The vehicle is {} studs long at {} wide; {class} vehicle is {lo} to {hi} studs long.",
                        f.length, f.width
                    ),
                    if f.length > hi {
                        "Compress its length as sets do: a shorter hood, cab, and bed (guide vehicles).".into()
                    } else {
                        "Give it its class's length, or build it narrower (guide vehicles).".into()
                    },
                ));
            }
        }
    }
    if on(Rule::DatedPart)
        && let Some(pack) = pack
    {
        let mut done = HashSet::new();
        for i in 0..m.placed.len() {
            let part = m.placed[i].p.part.as_str();
            if m.kind(i).is_none() || !done.insert(part) {
                continue;
            }
            // A pack that can't answer is an error, as it is for part_unavailable, not a clean bill.
            let Some(years) = pack.set_years(index, part)? else {
                continue;
            };
            if !years_class(years).1 {
                continue;
            }
            let Some(current) = pack.current_for(index, part)? else {
                continue;
            };
            let parts: Vec<usize> = (0..m.placed.len()).filter(|&j| m.placed[j].p.part == part).collect();
            let name = m.kind(i).map_or("", |k| k.name.as_str());
            let theirs = index
                .part(&current)?
                .map_or_else(|| "a current part".to_string(), |p| p.name);
            out.push(Raw::new(
                Rule::DatedPart,
                parts.clone(),
                center(&parts),
                format!(
                    "{part} ({name}) hasn't been in a set since {}; current sets use {current} ({theirs}) for it.",
                    years[1]
                ),
                format!("Use {current} instead."),
            ));
        }
    }
    Ok(out)
}

/// A male cylinder of a stud's size, running up from its base.
fn is_up_stud(c: &super::connectors::Connector) -> bool {
    c.kind == Kind::Cyl
        && c.gender == Gender::Male
        && c.axis.dot(UP) > 0.9
        && c.len() <= STUD_LEN
        && c.secs
            .first()
            .is_some_and(|s| (STUD_RADIUS.0..=STUD_RADIUS.1).contains(&s.radius))
}

/// Whether a connection of placement `i` seats on the stud from `base` to `tip`.
fn mated(m: &Model, i: usize, base: DVec3, tip: DVec3) -> bool {
    m.links
        .iter()
        .filter(|l| l.kind == Kind::Cyl && (l.a == i || l.b == i))
        .any(|l| distance_to_segment(l.at, base, tip) <= SEAT)
}

/// Whether another part's solid body holds the point `p` (just above a stud's tip).
fn covered(m: &Model, i: usize, p: DVec3) -> bool {
    (0..m.placed.len()).any(|j| {
        if j == i || !m.boxes[j].is_some_and(|b| b.min.cmple(p).all() && b.max.cmpge(p).all()) {
            return false;
        }
        let local = m.placed[j].m.inverse().transform_point3(p);
        m.proxies[j].iter().any(|b| {
            let (min, max) = (
                DVec3::new(b[0] as f64, b[1] as f64, b[2] as f64),
                DVec3::new(b[3] as f64, b[4] as f64, b[5] as f64),
            );
            min.cmple(local + 0.5).all() && max.cmpge(local - 0.5).all()
        })
    })
}

fn distance_to_segment(p: DVec3, a: DVec3, b: DVec3) -> f64 {
    let ab = b - a;
    let t = if ab.length_squared() < 1e-12 {
        0.0
    } else {
        ((p - a).dot(ab) / ab.length_squared()).clamp(0.0, 1.0)
    };
    (a + ab * t).distance(p)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn basic_is_a_plain_brick_or_plate_by_its_size_alone() {
        assert!(basic("Brick 1 x 6"));
        assert!(basic("Plate 2 x 6"));
        assert!(basic("Brick 1 x 2 x 5"));
        assert!(!basic("Brick 1 x 1 with Stud on 1 Side"));
        assert!(!basic("Plate 1 x 2 with Handle"));
        assert!(!basic("Brick 2 x 2 Round"));
        assert!(!basic("Tile 1 x 2"));
    }

    #[test]
    fn newer_and_dated_by_their_boundary_years() {
        assert_eq!(years_class([2010, 2026]), (true, false), "first in 2010 is newer");
        assert_eq!(years_class([2009, 2026]), (false, false));
        assert_eq!(years_class([1990, 2010]), (false, true), "last in 2010 is dated");
        assert_eq!(years_class([1990, 2011]), (false, false));
        assert_eq!(of_pack(0, 0), None, "a pack that knows no part says nothing");
        assert_eq!(of_pack(1, 3), Some(0.33));
    }

    #[test]
    fn a_stud_counts_only_facing_up() {
        use crate::check::connectors::parse_one;
        let stud = "!LDCAD SNAP_CYL [gender=M] [caps=one] [secs=R 6 4] [pos=0 0 0]";
        assert!(is_up_stud(&parse_one(stud)), "an LDraw stud runs up (−Y)");
        let down = "!LDCAD SNAP_CYL [gender=M] [caps=one] [secs=R 6 4] [pos=0 0 0] [ori=1 0 0 0 -1 0 0 0 -1]";
        assert!(!is_up_stud(&parse_one(down)), "a part upside down shows no stud");
        let anti = "!LDCAD SNAP_CYL [gender=F] [caps=one] [secs=R 6 4] [pos=0 0 0]";
        assert!(!is_up_stud(&parse_one(anti)));
        let axle = "!LDCAD SNAP_CYL [gender=M] [caps=one] [secs=R 6 40] [pos=0 0 0]";
        assert!(!is_up_stud(&parse_one(axle)), "longer than a stud");
    }

    #[test]
    fn shaping_parts_by_category_and_name() {
        assert!(shaping("Slope Brick Curved 2 x 2 x 0.667", "Slope"));
        assert!(shaping("Tile 1 x 2 with Groove", "Tile"));
        assert!(shaping("Brick 1 x 1 with Stud on 1 Side", "Brick"));
        assert!(shaping("Bracket 1 x 2 - 1 x 2 Down", "Bracket"));
        assert!(!shaping("Brick 1 x 6", "Brick"));
        assert!(!shaping("Plate 2 x 6", "Plate"));
    }
}
