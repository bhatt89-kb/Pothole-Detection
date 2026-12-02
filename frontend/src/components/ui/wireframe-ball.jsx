import { useEffect, useRef } from 'react';

export default function WireframeBall() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return undefined;
    const ctx = canvas.getContext('2d');
    const size = 144;
    canvas.width = size;
    canvas.height = size;

    let rotX = 0.4;
    let rotY = 0.2;
    let velX = 0.008;
    let velY = 0.014;
    let dragging = false;
    let lastX = 0;
    let lastY = 0;
    let raf = 0;

    // Generate geodesic sphere vertices
    const points = [];
    const latSteps = 8;
    const lonSteps = 12;
    for (let i = 0; i <= latSteps; i++) {
      const theta = (i * Math.PI) / latSteps;
      for (let j = 0; j < lonSteps; j++) {
        const phi = (j * 2 * Math.PI) / lonSteps;
        points.push({
          x: Math.sin(theta) * Math.cos(phi),
          y: Math.cos(theta),
          z: Math.sin(theta) * Math.sin(phi)
        });
      }
    }

    const onDown = e => {
      dragging = true;
      lastX = e.clientX;
      lastY = e.clientY;
    };
    const onMove = e => {
      if (!dragging) return;
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      velY = dx * 0.008;
      velX = dy * 0.008;
      rotY += velY;
      rotX += velX;
      lastX = e.clientX;
      lastY = e.clientY;
    };
    const onUp = () => {
      dragging = false;
    };

    canvas.addEventListener('pointerdown', onDown);
    window.addEventListener('pointermove', onMove);
    window.addEventListener('pointerup', onUp);

    const project = p => {
      const cosY = Math.cos(rotY);
      const sinY = Math.sin(rotY);
      const x1 = p.x * cosY - p.z * sinY;
      const z1 = p.z * cosY + p.x * sinY;

      const cosX = Math.cos(rotX);
      const sinX = Math.sin(rotX);
      const y2 = p.y * cosX - z1 * sinX;
      const z2 = z1 * cosX + p.y * sinX;

      const scale = 48 / (2.4 - z2);
      return {
        x: size / 2 + x1 * scale * 2.1,
        y: size / 2 + y2 * scale * 2.1,
        z: z2
      };
    };

    const render = () => {
      if (!dragging) {
        rotX += velX;
        rotY += velY;
        velX *= 0.985;
        velY = velY * 0.985 + 0.012 * 0.015;
      }

      ctx.clearRect(0, 0, size, size);
      const projected = points.map(project);

      ctx.strokeStyle = 'rgba(168, 85, 247, 0.35)';
      ctx.lineWidth = 0.9;

      for (let i = 0; i < projected.length; i++) {
        for (let j = i + 1; j < projected.length; j++) {
          const dx = points[i].x - points[j].x;
          const dy = points[i].y - points[j].y;
          const dz = points[i].z - points[j].z;
          const dist = Math.hypot(dx, dy, dz);
          if (dist < 0.62) {
            ctx.beginPath();
            ctx.moveTo(projected[i].x, projected[i].y);
            ctx.lineTo(projected[j].x, projected[j].y);
            ctx.stroke();
          }
        }
      }

      for (const pt of projected) {
        ctx.beginPath();
        ctx.arc(pt.x, pt.y, pt.z > 0 ? 1.8 : 1.1, 0, Math.PI * 2);
        ctx.fillStyle = pt.z > 0 ? '#c084fc' : 'rgba(168, 85, 247, 0.35)';
        ctx.fill();
      }

      raf = requestAnimationFrame(render);
    };

    render();
    return () => {
      cancelAnimationFrame(raf);
      canvas.removeEventListener('pointerdown', onDown);
      window.removeEventListener('pointermove', onMove);
      window.removeEventListener('pointerup', onUp);
    };
  }, []);

  return (
    <canvas
      ref={canvasRef}
      title="Drag to spin"
      className="cursor-grab active:cursor-grabbing select-none"
    />
  );
}