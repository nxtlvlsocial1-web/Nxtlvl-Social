      /* Scene 6 DIRGHA SUTRATA (procrastination). Shots joined by cuts, each with only a slow drift: desk | close (shrug) | wide (stamping) | the block.
         Face blends: bored glance at the tasks -> easy smile (ez) -> looks up at the block (up) -> shocked (shock). */
      const S = { az: -8 * D, el: 8 * D, dist: 5.3, tx: -0.15, ty: 2.02, tz: 0, shake: 0, shrug: 0, cal: 0, blockIn: 0, rot: 0, wob: 0, thump: 0, fall: 0, shock: 0, look: 1, ez: 0, up: 0, pop: 0,
                  s0: 0, s1: 0, s2: 0, s3: 0, m0: 0, m1: 0, m2: 0, m3: 0 };
      tl.to(S, { dist: 4.95, duration: 3.19, ease: "none" }, 0);
      tl.to(S, { look: 0.3, duration: 0.5, ease: "sine.inOut" }, 1.2); tl.to(S, { look: 1, duration: 0.5, ease: "sine.inOut" }, 2.1);
      // (cut) "You often say, I'll do it later": shrug + relaxed easy smile, close on the face
      tl.set(S, { dist: 3.85, az: -4 * D, el: 4 * D, tx: 0, ty: 2.1, tz: -0.2 }, 3.2);
      tl.to(S, { dist: 3.7, duration: 1.12, ease: "none" }, 3.21);
      tl.to(S, { look: 0, duration: 0.4, ease: "sine.inOut" }, 3.3);
      tl.to(S, { ez: 1, duration: 0.3, ease: "sine.inOut" }, 3.8);
      tl.to(S, { shrug: 1, duration: 0.7, ease: "sine.inOut" }, 3.62);
      pop(3.95, 0.5);
      tl.to(S, { cal: 7, duration: 2.6, ease: "none" }, 3.3);
      // (cut) tasks get stamped LATER and slide onto the tomorrow pile
      tl.set(S, { dist: 6.6, az: -6 * D, el: 12 * D, tx: 0.05, ty: 1.72, tz: 0.1 }, 4.34);
      tl.to(S, { shrug: 0.25, duration: 0.4, ease: "sine.inOut" }, 4.5);
      [4.4, 4.62, 4.84, 5.06].forEach((t, i) => { tl.to(S, { ["s" + i]: 1, duration: 0.2, ease: "sine.out" }, t); tl.to(S, { ["m" + i]: 1, duration: 0.5, ease: "none" }, t + 0.22); });
      // (cut) "later quietly turns to never": the LATER block over his head; he looks up, still smiling; the word turns to NEVER; shock
      tl.set(S, { dist: 5.45, ty: 2.32, az: 0, el: 6 * D, tx: 0, blockIn: 1 }, 5.22);
      tl.to(S, { dist: 5.3, duration: 2.1, ease: "none" }, 5.23);
      tl.to(S, { up: 1, duration: 0.5, ease: "sine.inOut" }, 5.4);
      tl.to(S, { wob: 1, duration: 0.9, ease: "sine.inOut" }, 5.7);
      tl.to(S, { rot: 1, duration: 0.3, ease: "sine.inOut" }, 6.68);
      bump(6.86, 1, "thump");
      tl.to(S, { shock: 1, shrug: 0, duration: 0.4, ease: "sine.inOut" }, 6.9);
      tl.to(S, { pop: 1, duration: 0.1, ease: "sine.out" }, 6.96); tl.to(S, { pop: 0, duration: 0.26, ease: "sine.inOut" }, 7.06);
