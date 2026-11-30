import { motion, useReducedMotion } from "motion/react";

const Card = ({
  ref,
  style,
  text,
  image,
  containerRef,
  dragConstraints,
  className,
  children,
  x,
  y,
  rotate,
  onDragEnd,
  onPointerDown,
  ...rest
}) => {
  const prefersReducedMotion = useReducedMotion();
  const mergedStyle = {
    ...style,
    ...(x !== undefined ? { x } : null),
    ...(y !== undefined ? { y } : null),
    ...(rotate !== undefined ? { rotate } : null),
  };

  const dragProps = {
    drag: true,
    dragConstraints: dragConstraints ?? containerRef,
    dragElastic: prefersReducedMotion ? 0 : 0.12,
    dragMomentum: false,
    dragTransition: prefersReducedMotion
      ? { bounceStiffness: 1000, bounceDamping: 100 }
      : { bounceStiffness: 320, bounceDamping: 32 },
    onDragEnd,
    onPointerDown,
  };

  return image && !text && !children ? (
    <motion.img
      ref={ref}
      className={className || "absolute w-15 cursor-grab"}
      src={image}
      style={mergedStyle}
      {...dragProps}
      {...rest}
    />
  ) : (
    <motion.div
      ref={ref}
      className={
        className ||
        "absolute px-1 py-4 text-xl text-center rounded-full ring ring-gray-700 font-extralight bg-storm w-[12rem] cursor-grab"
      }
      style={mergedStyle}
      {...dragProps}
      {...rest}
    >
      {children ?? text}
    </motion.div>
  );
};

export default Card;
