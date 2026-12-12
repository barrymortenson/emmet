// SPDX-License-Identifier: AGPL-3.0-or-later
//! `vehicle_facing` (session E11, D-65): on a vehicle, the parts whose way round a render hides from the agent. A hood
//! slope ahead of the windscreen falls toward the grille, and a light at the front or the back faces out of that face,
//! as current sets build them; a lamp facing sideways is a side marker. Barry's E11 pickup had its hood's curved slopes
//! on backwards and its tail lights lying on top of the bed.
//!
//! The vehicle's long axis is its footprint's longer side, and its front the end its windscreen (else its steering
//! wheel) sits toward. A slope's fall is read from its collision proxy: the side of its top that is lower, so it holds
//! for any slope the library has, curved or straight, whichever way its file draws it.

use std::collections::HashMap;

use glam::DVec3;

use super::proxy::ProxyBox;
use super::{Model, Raw, Rule, dsl_point};
use crate::ldraw::geometry::Aabb;

/// The LDraw colors a vehicle's lamps are made in: trans red, neon orange, yellow, clear, neon yellow, orange, bright
/// light orange, fire yellow.
const LAMP_COLORS: [u32; 8] = [36, 38, 46, 47, 54, 57, 231, 234];
/// The largest lamp, in LDU across: 2 studs.
const LAMP_SIZE: f64 = 40.0;
/// How near the front or back end a lamp is, in LDU along the long axis, to be that end's lamp.
const END: f64 = 30.0;
/// The least a slope's top falls from one half to the other, in LDU, for it to have a way it falls.
const FALL: f64 = 4.0;

/// Which way a slope's top falls in its own frame (a unit vector along x or z), or None for a part whose top is flat,
/// or falls two ways alike (a double-curved corner).
fn fall(boxes: &[ProxyBox]) -> Option<DVec3> {
    // The top of each 1 LDU column, as a height (LDraw's −Y is up).
    let mut top: HashMap<(i16, i16), i16> = HashMap::new();
    for b in boxes {
        for x in b[0]..b[3] {
            for z in b[2]..b[5] {
                let h = top.entry((x, z)).or_insert(i16::MIN);
                *h = (*h).max(-b[1]);
            }
        }
    }
    if top.is_empty() {
        return None;
    }
    let n = top.len() as f64;
    let (cx, cz) = top.keys().fold((0.0, 0.0), |(a, b), &(x, z)| {
        (a + f64::from(x) + 0.5, b + f64::from(z) + 0.5)
    });
    let (cx, cz) = (cx / n, cz / n);
    let rise = |key: &dyn Fn(i16, i16) -> f64, c: f64| {
        let (mut hi, mut nh, mut lo, mut nl) = (0.0, 0.0, 0.0, 0.0);
        for (&(x, z), &h) in &top {
            if key(x, z) > c {
                hi += f64::from(h);
                nh += 1.0;
            } else {
                lo += f64::from(h);
                nl += 1.0;
            }
        }
        if nh == 0.0 || nl == 0.0 { 0.0 } else { hi / nh - lo / nl }
    };
    let rx = rise(&|x, _| f64::from(x) + 0.5, cx);
    let rz = rise(&|_, z| f64::from(z) + 0.5, cz);
    let (big, small) = if rx.abs() >= rz.abs() { (rx, rz) } else { (rz, rx) };
    if big.abs() < FALL || small.abs() * 2.0 > big.abs() {
        return None;
    }
    // It falls away from the higher half.
    Some(if rx.abs() >= rz.abs() {
        DVec3::new(-rx.signum(), 0.0, 0.0)
    } else {
        DVec3::new(0.0, 0.0, -rz.signum())
    })
}

/// Whether placement `p` is one of `original`'s parts where it put it (the same part, place, and turn): the set's own
/// design, which a model started from it keeps.
fn from_the_set(p: &crate::ldraw::placements::Placement, original: &[crate::ldraw::placements::Placement]) -> bool {
    original.iter().any(|o| {
        o.part.eq_ignore_ascii_case(&p.part)
            && (0..3).all(|k| (o.matrix[12 + k] - p.matrix[12 + k]).abs() <= 1.0)
            && (0..12).all(|k| (o.matrix[k] - p.matrix[k]).abs() <= 0.01)
    })
}

/// The findings, leaving out the parts `original` (the official model the project started from, or none) has where
/// they are.
pub(super) fn findings(m: &Model, original: &[crate::ldraw::placements::Placement]) -> Vec<Raw> {
    let n = m.placed.len();
    let name = |i: usize| m.kind(i).map_or("", |k| k.name.as_str());
    let category = |i: usize| m.kind(i).map_or("", |k| k.category.as_str());
    let Some((lo, hi)) = m.boxes.iter().flatten().fold(None::<(DVec3, DVec3)>, |acc, b| {
        Some(acc.map_or((b.min, b.max), |(lo, hi)| (lo.min(b.min), hi.max(b.max))))
    }) else {
        return Vec::new();
    };
    // The long axis: LDraw's x or z, whichever the vehicle is longer along.
    let size = hi - lo;
    let axis = if size.x >= size.z { DVec3::X } else { DVec3::Z };
    let along = |v: DVec3| v.dot(axis);
    let mid = along((lo + hi) / 2.0);
    // The front: the end the windscreen sits toward, else the steering wheel.
    let marks =
        |want: &dyn Fn(usize) -> bool| -> Vec<usize> { (0..n).filter(|&i| want(i) && m.boxes[i].is_some()).collect() };
    let mut shields = marks(&|i| category(i) == "Windscreen");
    if shields.is_empty() {
        shields = marks(&|i| name(i).contains("Steering"));
    }
    if shields.is_empty() {
        return Vec::new();
    }
    let center = |i: usize| m.boxes[i].as_ref().map_or(DVec3::ZERO, |b| (b.min + b.max) / 2.0);
    let shield_at = shields.iter().map(|&i| along(center(i))).sum::<f64>() / shields.len() as f64;
    if (shield_at - mid).abs() < 10.0 {
        return Vec::new();
    }
    let sign = (shield_at - mid).signum();
    let front = axis * sign;
    // How far ahead of the windscreen's front edge a point is (positive ahead), and the windscreen's top.
    let shield_front = shields
        .iter()
        .filter_map(|&i| m.boxes[i].as_ref())
        .map(|b| along(b.min).max(along(b.max)) * sign)
        .fold(f64::NEG_INFINITY, f64::max);
    let shield_top = shields
        .iter()
        .filter_map(|&i| m.boxes[i].as_ref())
        .map(|b| b.min.y)
        .fold(f64::INFINITY, f64::min);
    let (back_end, front_end) = {
        let (a, b) = (along(lo) * sign, along(hi) * sign);
        (a.min(b), a.max(b))
    };
    let up = DVec3::NEG_Y;
    // Whether another part stands over the box `b` (its top within a plate above, overlapping it across), so a lamp
    // under it doesn't show; and whether one ahead of `b` within two studs, beside it, rises higher than its top, as a
    // hood scoop does in front of the slope that falls back from it.
    let lateral = DVec3::Y.cross(axis).abs();
    let overlaps =
        |a: &Aabb, c: &Aabb, v: DVec3| a.min.dot(v) < c.max.dot(v) - 1.0 && c.min.dot(v) < a.max.dot(v) - 1.0;
    let covered = |i: usize, b: &Aabb| {
        (0..n).any(|j| {
            j != i
                && m.boxes[j].as_ref().is_some_and(|c| {
                    c.max.y <= b.min.y + 1.0
                        && c.max.y >= b.min.y - 8.0
                        && overlaps(b, c, DVec3::X)
                        && overlaps(b, c, DVec3::Z)
                })
        })
    };
    let higher_ahead = |i: usize, b: &Aabb| {
        let (near, far) = {
            let (p, q) = (along(b.min) * sign, along(b.max) * sign);
            (p.max(q), p.max(q) + 40.0)
        };
        (0..n).any(|j| {
            j != i
                && m.boxes[j].as_ref().is_some_and(|c| {
                    let (p, q) = (along(c.min) * sign, along(c.max) * sign);
                    p.min(q) < far && p.max(q) > near - 1.0 && c.min.y < b.min.y - 1.0 && overlaps(b, c, lateral)
                })
        })
    };
    // Whether the hood carries on flat ahead of `b` at its foot (a part whose top is level with `b`'s bottom, within
    // two studs ahead, beside it): then `b` sits on the hood as a scoop, not as its front edge.
    let hood_goes_on = |i: usize, b: &Aabb| {
        let near = {
            let (p, q) = (along(b.min) * sign, along(b.max) * sign);
            p.max(q)
        };
        (0..n).any(|j| {
            j != i
                && m.boxes[j].as_ref().is_some_and(|c| {
                    let (p, q) = (along(c.min) * sign, along(c.max) * sign);
                    p.max(q) > near + 10.0
                        && p.min(q) < near + 40.0
                        && (c.min.y - b.max.y).abs() <= 2.0
                        && overlaps(b, c, lateral)
                })
        })
    };
    let mut falls: HashMap<&str, Option<DVec3>> = HashMap::new();
    let mut out = Vec::new();
    for i in 0..n {
        let Some(b) = m.boxes[i].as_ref() else { continue };
        let q = &m.placed[i];
        if from_the_set(q.p, original) {
            continue;
        }
        let r = glam::DMat3::from_mat4(q.m);
        let ahead = along(center(i)) * sign;
        let part_up = r * DVec3::NEG_Y;
        let fall_local = *falls.entry(q.p.part.as_str()).or_insert_with(|| {
            if category(i) == "Slope" {
                fall(&m.proxies[i])
            } else {
                None
            }
        });
        // A hood slope: upright, ahead of the windscreen, below its top, falling toward the cab.
        if let Some(f) = fall_local
            && part_up.dot(up) > 0.9
            && ahead > shield_front
            && b.max.y > shield_top
            && (r * f).dot(front) < -0.7
            && !higher_ahead(i, b)
            && !hood_goes_on(i, b)
        {
            out.push(Raw::new(
                Rule::VehicleFacing,
                vec![i],
                dsl_point(q.m.w_axis.truncate()),
                format!(
                    "{} ({}) is ahead of the windscreen and falls toward the cab: a hood slopes down to the grille.",
                    q.p.id,
                    name(i)
                ),
                "Turn it a half turn so its low edge faces the front, or take a slope that falls that way. A hood scoop \
                 that opens to the front is the one slope that falls back."
                    .into(),
            ));
            continue;
        }
        // A lamp at the front or the back end: it faces out of that end.
        let lamp = LAMP_COLORS.contains(&q.p.color)
            && !["Windscreen", "Window", "Glass", "Panel"].contains(&category(i))
            && (b.max - b.min).x.min((b.max - b.min).z) <= LAMP_SIZE + 1.0;
        let (end, out_dir) = if ahead >= front_end - END {
            ("front", front)
        } else if ahead <= back_end + END {
            ("back", -front)
        } else {
            continue;
        };
        if !lamp {
            continue;
        }
        let face = match fall_local {
            Some(f) => (part_up + r * f).normalize(),
            None => part_up,
        };
        // Facing up, not out: a lamp lying on top of the end. One facing sideways is a side marker, as sets have.
        if face.dot(up) > 0.7 && face.dot(out_dir) < 0.5 && !covered(i, b) {
            out.push(Raw::new(
                Rule::VehicleFacing,
                vec![i],
                dsl_point(q.m.w_axis.truncate()),
                format!(
                    "{} ({}), a light at the vehicle's {end}, faces up: a set builds its lights into the front and \
                     back faces, facing out.",
                    q.p.id,
                    name(i)
                ),
                format!(
                    "Mount it facing out of the {end} face: on a brick or bracket with a stud on its {end} side, or a \
                     headlight brick."
                ),
            ));
        }
    }
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn a_slope_falls_away_from_its_high_half() {
        // A 2 x 1 slope drawn as LDraw draws 3040: high at +z (the back), low at −z.
        let boxes: Vec<ProxyBox> = vec![[-20, -24, 0, 20, 0, 10], [-20, -8, -10, 20, 0, 0]];
        assert_eq!(fall(&boxes), Some(DVec3::new(0.0, 0.0, -1.0)));
        // A flat plate has no fall.
        assert_eq!(fall(&[[-20, -8, -10, 20, 0, 10]]), None);
        // A corner that falls two ways alike has none either.
        let corner: Vec<ProxyBox> = vec![[0, -24, 0, 10, 0, 10], [-10, -8, -10, 0, 0, 10], [0, -8, -10, 10, 0, 0]];
        assert_eq!(fall(&corner), None);
    }
}
