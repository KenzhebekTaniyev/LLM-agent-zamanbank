import { motion } from "framer-motion";

export default function TypingDots({ size = 8, color = "bg-gray-100" }) {
    return (
        // <div className="block">
            <div className="inline-flex items-center justify-center gap-1 rounded-xl bg-gray-400 p-3">
                {[0, 1, 2].map((i) => (
                    <motion.span
                        key={i}
                        className={`${color} rounded-full`}
                        style={{ width: size, height: size }}
                        animate={{
                            scale: [1, 1.3, 1],
                            opacity: [0.6, 1, 0.6],
                        }}
                        transition={{
                            duration: 0.8,
                            repeat: Infinity,
                            delay: i * 0.2,
                            ease: "easeInOut",
                        }}
                    />
                ))}
            </div>
        // </div>
    )}