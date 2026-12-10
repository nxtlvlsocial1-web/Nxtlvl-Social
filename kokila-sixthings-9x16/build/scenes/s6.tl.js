      /* Scene 6 DIRGHA SUTRATA (procrastination). Face blends: bored glance at the tasks -> easy smile (ez) -> looks up at the block (up) -> shocked (shock). */
      const S = { az: -8 * D, el: 8 * D, dist: 5.3, tx: -0.15, ty: 2.02, tz: 0, shake: 0, shrug: 0, cal: 0, blockIn: 0, rot: 0, fall: 0, shock: 0, look: 1, ez: 0, up: 0, pop: 0,
                  s0: 0, s1: 0, s2: 0, s3: 0, m0: 0, m1: 0, m2: 0, m3: 0 };
      tl.to(S, { dist: 4.9, duration: 2.95, ease: "sine.out" }, 0);
      tl.to(S, { look: 0.3, duration: 0.3, ease: "sine.inOut" }, 1.3); tl.to(S, { look: 1, duration: 0.3, ease: "sine.inOut" }, 2.2);
      // "You often say, I'll do it later": shrug + relaxed easy smile (close on the face)
      tl.to(S, { dist: 3.7, az: -4 * D, el: 4 * D, tx: 0, ty: 2.1, tz: -0.2, duration: 0.8, ease: "sine.inOut" }, 3.0);
      tl.to(S, { look: 0, duration: 0.3 }, 3.3);
      tl.to(S, { ez: 1, duration: 0.25, ease: "power2.out" }, 3.82);
      tl.to(S, { shrug: 1, duration: 0.34, ease: "sine.inOut" }, 3.88);
      pop(3.9, 0.8);
      tl.to(S, { cal: 7, duration: 2.6, ease: "none" }, 3.3);
      // (cut) tasks get stamped LATER and slide onto the tomorrow pile
      tl.set(S, { dist: 6.6, az: -6 * D, el: 12 * D, tx: 0.05, ty: 1.72, tz: 0.1 }, 4.34);
      tl.to(S, { shrug: 0.25, duration: 0.4, ease: "sine.inOut" }, 4.5);
      [4.4, 4.62, 4.84, 5.06].forEach((t, i) => { tl.to(S, { ["s" + i]: 1, duration: 0.18, ease: "power2.out" }, t); tl.to(S, { ["m" + i]: 1, duration: 0.42, ease: "sine.inOut" }, t + 0.2); });
      // "later quietly turns to never": the LATER block appears over his head; he looks up, still smiling; it rolls over to NEVER; shock
      tl.to(S, { blockIn: 1, duration: 0.4, ease: "power2.out" }, 5.2);
      tl.to(S, { dist: 5.4, ty: 2.32, az: 0, el: 6 * D, tx: 0, duration: 0.8, ease: "sine.inOut" }, 5.2);
      tl.to(S, { up: 1, duration: 0.3, ease: "power2.out" }, 5.5);
      tl.to(S, { rot: 0.14, duration: 0.9, ease: "sine.inOut" }, 5.7);
      tl.to(S, { rot: 1, duration: 0.4, ease: "sine.inOut" }, 6.6);
      tl.to(S, { shake: 1, duration: 0.08, ease: "sine.out" }, 6.98); tl.to(S, { shake: 0, duration: 0.26, ease: "sine.inOut" }, 7.06);
      tl.to(S, { fall: 1, duration: 0.4, ease: "none" }, 6.95);
      tl.to(S, { shock: 1, shrug: 0, duration: 0.24, ease: "power2.out" }, 6.96);
      tl.to(S, { pop: 1, duration: 0.1, ease: "sine.out" }, 6.96); tl.to(S, { pop: 0, duration: 0.26, ease: "sine.inOut" }, 7.06);
