// SPDX-License-Identifier: AGPL-3.0-or-later
// compare's camera angle (session E5): yaw 0 is the front view, 90 the right, 180 the back; pitch 90 looks from above,
// and straight up or down still gives a camera lookAt can use. Runs against the built package (dist/).
import assert from "node:assert/strict";
import { test } from "node:test";
import { angleView, viewDirection } from "@emmet/viewer";

const near = (a, b, why) => a.forEach((v, i) => assert.ok(Math.abs(v - b[i]) < 1e-6, `${why}: ${a} vs ${b}`));
const dir = (yaw, pitch) => {
  const d = angleView(yaw, pitch).dir;
  return [d.x, d.y, d.z];
};

test("yaw turns around the model the way the named views do", () => {
  near(dir(0, 0), viewDirection("front"), "yaw 0");
  near(dir(90, 0), viewDirection("right"), "yaw 90");
  near(dir(180, 0), viewDirection("back"), "yaw 180");
  near(dir(-90, 0), viewDirection("left"), "yaw -90");
});

test("pitch looks down onto the model, and straight up or down stays a usable camera", () => {
  assert.ok(dir(0, 45)[1] > 0.7, "pitch 45 is from above");
  for (const pitch of [90, -90]) {
    const d = dir(30, pitch);
    assert.ok(d.every(Number.isFinite), `pitch ${pitch}: ${d}`);
    assert.ok(Math.abs(d[1]) < 1, `pitch ${pitch} isn't parallel to up: ${d}`);
  }
  assert.throws(() => angleView(0, 91), /-90 to 90/);
  assert.throws(() => angleView(Number.NaN, 0), /finite yaw/);
});
