import { useState } from "react";
import { motion } from "motion/react"
function Navigation({ onLinkClick }) {
  return (
    <ul className="nav-ul">
      <li className="nav-li">
        <a href="#Home" className="nav-link" onClick={onLinkClick}>
          Home
        </a>
      </li>
      <li className="nav-li">
        <a href="#About" className="nav-link" onClick={onLinkClick}>
          About
        </a>
      </li>
      <li className="nav-li">
        <a href="#Projects" className="nav-link" onClick={onLinkClick}>
          Projects
        </a>
      </li>
      <li className="nav-li">
        <a href="#Contact" className="nav-link" onClick={onLinkClick}>
          Contact
        </a>
      </li>
    </ul>
  );
}
const Navbar = () => {
  const [isOpen, setIsOpen] = useState(false);
  return (
    <div className="fixed top-0 inset-x-0 z-25 w-full backdrop-blur-lg bg-primary/40 ">
      <div className="mx-auto c-space max-w-7xl">
        <div className="flex items-center justify-between py-2 sm:py-0">
          <a
            href="/"
            className="text-xl font-bold transition-colors text-neutral-400 hover:text-white"
          >
            Bradley
          </a>
          <button
            type="button"
            onClick={() => setIsOpen(!isOpen)}
            aria-label={isOpen ? "Close navigation menu" : "Open navigation menu"}
            aria-expanded={isOpen}
            className="flex cursor-pointer text-neutral-400 hover:text-white focus:outline-none sm:hidden"
          >
            <img
              src={isOpen ? "/assets/close.svg" : "/assets/menu.svg"}
              className="w-6 h-6"
              alt=""
            />
          </button>
          <nav className="hidden sm:flex">
            <Navigation />
          </nav>
        </div>
      </div>
      {isOpen && (
        <motion.div
            className="block overflow-hidden text-center sm:hidden"
            initial={{opacity: 0, x: -10}}
            animate={{opacity: 1, x: 0}}
            style={{maxHeight:"100vh"}}
            transition={{duration: 1}}
            >
          <nav className="pb-5">
            <Navigation onLinkClick={() => setIsOpen(false)} />
          </nav>
        </motion.div>
      )}
    </div>
  );
};

export default Navbar;
