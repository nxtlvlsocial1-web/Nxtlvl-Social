      /* Scene 4 KRODH (anger). Shots: A close on the furious hero + gauge, B two-shot with the bridge, C close on the hurt second person, D close on the hero under the falling stars.
         Face blends (see assets/js/face2d.js FACE presets): f1 annoyed->furious, f2 ->shout, f3 ->shocked, f4 ->regret; o1 calm->worried, o2 ->hurt. */
      const HX = -1.45, OX = 1.4;
      const S = { az: 8 * D, el: 4 * D, dist: 4.35, tx: HX - 0.42, ty: 1.76, tz: 0.1, shake: 0, flush: 0, steam: 0, needle: 0, rage: 0, crack: 0, brk: 0, turn: 0, stars: 0, pop: 0, hRot: 0.35,
                  f1: 0, f2: 0, f3: 0, f4: 0, gx: 0.3, o1: 0, o2: 0, tearY: 0, oPop: 0 };
      // A: fury builds (brows lead, the mouth follows), vein pops on "anger"
      tl.to(S, { f1: 1, rage: 1, duration: 0.8, ease: "power2.in" }, 0.25);
      tl.to(S, { flush: 1, duration: 0.95, ease: "power2.in" }, 0.3);
      tl.to(S, { needle: 0.55, duration: 0.8, ease: "power1.in" }, 0.3);
      tl.to(S, { needle: 1, duration: 0.14, ease: "power3.in" }, 1.17);
      tl.to(S, { steam: 1, duration: 0.3 }, 0.9);
      tl.to(S, { pop: 1, duration: 0.07, ease: "power2.out" }, 1.24); tl.to(S, { pop: 0, duration: 0.4, ease: "elastic.out(1.2, 0.4)" }, 1.31);
      tl.set(S, { shake: 1 }, 1.31); tl.to(S, { shake: 0.2, duration: 0.4 }, 1.32);
      tl.to(S, { dist: 3.9, ty: 1.7, duration: 0.6, ease: "power1.inOut" }, 1.9);
      tl.to(S, { f2: 1, gx: 0.8, duration: 0.18, ease: "power2.out" }, 2.2);
      // B (cut): two islands and the glowing bridge; the hero shouts, the other person flinches; bridge cracks and breaks on "relationships"
      tl.set(S, { dist: 8.6, az: 0, el: 8 * D, tx: 0.12, ty: 1.35, tz: 0, shake: 0, hRot: 0.95 }, 2.56);
      tl.to(S, { dist: 8.0, duration: 1.45, ease: "none" }, 2.57);
      tl.to(S, { o1: 1, duration: 0.25, ease: "power2.out" }, 2.75);
      tl.to(S, { crack: 1, duration: 0.3, ease: "power2.in" }, 3.62);
      tl.set(S, { shake: 1 }, 3.99); tl.to(S, { shake: 0, duration: 0.35, ease: "power2.out" }, 4.0);
      tl.to(S, { brk: 1, duration: 0.5, ease: "power1.in" }, 3.99);
      tl.to(S, { f3: 1, steam: 0, rage: 0, duration: 0.14, ease: "power2.out" }, 3.99);
      tl.to(S, { flush: 0.25, duration: 0.6 }, 4.0);
      // C (cut): the second person, hurt, a tear, turns away
      tl.set(S, { dist: 4.2, az: -12 * D, el: 3 * D, tx: OX - 0.05, ty: 1.72, tz: 0 }, 4.06);
      tl.to(S, { o2: 1, duration: 0.2, ease: "power2.out" }, 3.99);
      tl.to(S, { oPop: 1, duration: 0.08 }, 4.0); tl.to(S, { oPop: 0, duration: 0.3, ease: "power2.out" }, 4.08);
      tl.to(S, { tearY: 1, duration: 0.6, ease: "power1.in" }, 4.1);
      tl.to(S, { turn: 1, duration: 0.42, ease: "power2.inOut" }, 4.26);
      // D (cut): the hero, regretful, as the five reputation stars above him shatter one by one
      tl.set(S, { dist: 4.3, az: 5 * D, el: 2 * D, tx: HX + 0.2, ty: 1.98, tz: 0.1, hRot: 0.12, gx: 0 }, 4.62);
      tl.to(S, { stars: 1, duration: 0.36, ease: "none" }, 4.56);
      tl.to(S, { f4: 1, duration: 0.3, ease: "power2.out" }, 4.95);
      tl.to(S, { dist: 4.1, duration: 1.1, ease: "none" }, 4.63);
