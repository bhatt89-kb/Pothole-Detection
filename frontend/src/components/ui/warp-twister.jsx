import { useEffect, useRef } from 'react';

export default function WarpTwister() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const ctx = canvas.getContext('2d');
    let raf = 0;
    let t = 0;

    const resize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };
    resize();
    window.addEventListener('resize', resize);

    const dust = Array.from({ length: 90 }, () => ({
      angle: Math.random() * Math.PI * 2,
      radius: 40 + Math.random() * 420,
      speed: 0.002 + Math.random() * 0.005,
      size: 0.8 + Math.random() * 1.8,
      alpha: 0.15 + Math.random() * 0.45
    }));

    const draw = () => {
      t += 0.012;
      const w = canvas.width;
      const h = canvas.height;
      const cx = w * 0.5;
      const cy = h * 0.45;

      ctx.fillStyle = 'rgba(7, 8, 13, 0.24)';
      ctx.fillRect(0, 0, w, h);

      // Twisting atmospheric rings
      for (let i = 0; i < 26; i++) {
        const progress = i / 26;
        const rx = 60 + progress * Math.max(w, h) * 0.52;
        const ry = rx * 0.56;
        const offsetX = Math.sin(t + progress * 4.2) * 55 * progress;
        const offsetY = Math.cos(t * 0.8 + progress * 3.6) * 35 * progress;
        const rot = t * 0.35 + progress * 1.6;

        ctx.save();
        ctx.translate(cx + offsetX, cy + offsetY);
        ctx.rotate(rot);
        ctx.beginPath();
        ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
        ctx.strokeStyle = `rgba(168, 85, 247, ${0.035 + (1 - progress) * 0.07})`;
        ctx.lineWidth = 1.4;
        ctx.stroke();
        ctx.restore();
      }

      // Drifting dust particles
      for (const p of dust) {
        p.angle += p.speed;
        const px = cx + Math.cos(p.angle + Math.sin(t) * 0.3) * p.radius;
        const py = cy + Math.sin(p.angle) * (p.radius * 0.62);
        ctx.beginPath();
        ctx.arc(px, py, p.size, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(192, 132, 252, ${p.alpha})`;
        ctx.fill();
      }

      raf = requestAnimationFrame(draw);
    };

    draw();
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener('resize', resize);
    };
  }, []);

  return <canvas ref={canvasRef} className="w-full h-full block" aria-hidden="true" />;
}
