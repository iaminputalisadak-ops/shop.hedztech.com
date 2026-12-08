import React, { useRef } from 'react';
import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion';

/**
 * Light 3D tilt wrapper. Keeps pointer events on children so links/buttons stay clickable.
 */
export default function Card3D({ children, className = '', style = {}, maxTilt = 12 }) {
  const ref = useRef(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const springConfig = { damping: 25, stiffness: 200 };
  const rotateX = useSpring(useTransform(y, [-0.5, 0.5], [maxTilt, -maxTilt]), springConfig);
  const rotateY = useSpring(useTransform(x, [-0.5, 0.5], [-maxTilt, maxTilt]), springConfig);

  const handleMouseMove = (e) => {
    if (!ref.current || maxTilt <= 0) return;
    const rect = ref.current.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    x.set((e.clientX - centerX) / (rect.width / 2));
    y.set((e.clientY - centerY) / (rect.height / 2));
  };

  const handleMouseLeave = () => {
    x.set(0);
    y.set(0);
  };

  return (
    <motion.div
      ref={ref}
      className={`card-3d ${className}`.trim()}
      style={{
        ...style,
        perspective: 1000,
        transformStyle: 'preserve-3d',
        position: 'relative',
        zIndex: 1,
        pointerEvents: 'auto',
        touchAction: 'manipulation',
      }}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      whileHover={maxTilt > 0 ? { scale: 1.02 } : undefined}
      transition={{ type: 'spring', stiffness: 300, damping: 20 }}
    >
      <motion.div
        style={{
          transformStyle: 'preserve-3d',
          rotateX: maxTilt > 0 ? rotateX : 0,
          rotateY: maxTilt > 0 ? rotateY : 0,
          pointerEvents: 'auto',
          position: 'relative',
          zIndex: 1,
        }}
      >
        {children}
      </motion.div>
    </motion.div>
  );
}
