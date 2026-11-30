import { motion } from "motion/react";
const Card = ({ style, text, image, containerRef, className, children }) => {
  return image && !text && !children ? (
    <motion.img
      className={className || "absolute w-15 cursor-grab"}
      src={image}
      style={style}
      whileHover={{ scale: 1.05 }}
      drag
      dragConstraints={containerRef}
      dragElastic={1}
    />
  ) : (
    <motion.div
      className={
        className ||
        "absolute px-1 py-4 text-xl text-center rounded-full ring ring-gray-700 font-extralight bg-storm w-[12rem] cursor-grab"
      }
      style={style}
      whileHover={{ scale: 1.05 }}
      drag
      dragConstraints={containerRef}
      dragElastic={1}
    >
      {children ?? text}
    </motion.div>
  );
};

export default Card;