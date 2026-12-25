const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const STEP = 1 / 240;

export const prefersReducedMotion = () => reducedMotion.matches;

export class Spring {
  constructor(onUpdate, { damping = 1, response = 0.35 } = {}) {
    this.value = 0;
    this.target = 0;
    this.velocity = 0;
    this.damping = damping;
    this.response = response;
    this.onUpdate = onUpdate;
  }

  set(value) {
    cancelAnimationFrame(this.frame);
    this.value = value;
    this.target = value;
    this.velocity = 0;
    this.onUpdate(value);
    this.settle();
  }

  to(target, { velocity = this.velocity, damping = this.damping } = {}) {
    this.settle();
    this.target = target;
    this.velocity = velocity;

    if (prefersReducedMotion()) {
      this.set(target);
      return Promise.resolve();
    }

    cancelAnimationFrame(this.frame);
    let previous = performance.now();

    const tick = (now) => {
      this.advance(Math.min(Math.max(now - previous, 0) / 1000, 0.064), damping);
      previous = now;

      if (Math.abs(this.velocity) < 5 && Math.abs(this.target - this.value) < 0.3) {
        this.set(this.target);
        return;
      }
      this.onUpdate(this.value);
      this.frame = requestAnimationFrame(tick);
    };

    this.frame = requestAnimationFrame(tick);
    return new Promise((resolve) => (this.resolve = resolve));
  }

  advance(seconds, damping) {
    const frequency = (2 * Math.PI) / this.response;

    for (let elapsed = 0; elapsed < seconds; elapsed += STEP) {
      const pull = frequency ** 2 * (this.target - this.value);
      this.velocity += (pull - 2 * damping * frequency * this.velocity) * STEP;
      this.value += this.velocity * STEP;
    }
  }

  settle() {
    this.resolve?.();
    this.resolve = null;
  }
}

export function project(velocity, deceleration = 0.998) {
  return ((velocity / 1000) * deceleration) / (1 - deceleration);
}

export function rubberband(overshoot, dimension, constant = 0.55) {
  return (overshoot * dimension * constant) / (dimension + constant * Math.abs(overshoot));
}
