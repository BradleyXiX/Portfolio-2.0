const ParallaxBackground = ({ shouldLoadMedia = true }) => {
  if (!shouldLoadMedia) {
    return <section className="absolute inset-0 bg-black/40" aria-hidden="true" />;
  }

  return (
    <section className="absolute inset-0 bg-black/40">
      <div className="relative h-screen overflow-y-hidden">
        {/* Background Sky (original JPEG kept; lossless WebP was larger) */}
        <img
          src="/assets/sky.jpg"
          alt=""
          aria-hidden="true"
          width={1820}
          height={1020}
          loading="eager"
          decoding="async"
          fetchPriority="high"
          className="absolute inset-0 w-full h-screen object-cover object-bottom -z-50 pointer-events-none select-none"
        />
        {/* Mountain Layer 3 */}
        <picture className="absolute inset-0 -z-40 pointer-events-none select-none">
          <source srcSet="/assets/optimized/mountain-3.webp" type="image/webp" />
          <img
            src="/assets/mountain-3.png"
            alt=""
            aria-hidden="true"
            width={1820}
            height={1020}
            loading="eager"
            decoding="async"
            fetchPriority="low"
            className="w-full h-full object-cover object-bottom"
          />
        </picture>
        {/* Planets */}
        <picture className="absolute inset-0 -z-30 pointer-events-none select-none">
          <source srcSet="/assets/optimized/planets.webp" type="image/webp" />
          <img
            src="/assets/planets.png"
            alt=""
            aria-hidden="true"
            width={1820}
            height={1020}
            loading="eager"
            decoding="async"
            fetchPriority="low"
            className="w-full h-full object-cover object-bottom"
          />
        </picture>
        {/* Mountain Layer 2 */}
        <picture className="absolute inset-0 -z-20 pointer-events-none select-none">
          <source srcSet="/assets/optimized/mountain-2.webp" type="image/webp" />
          <img
            src="/assets/mountain-2.png"
            alt=""
            aria-hidden="true"
            width={1820}
            height={1020}
            loading="eager"
            decoding="async"
            fetchPriority="low"
            className="w-full h-full object-cover object-bottom"
          />
        </picture>
        {/* Mountain Layer 1 */}
        <picture className="absolute inset-0 -z-10 pointer-events-none select-none">
          <source srcSet="/assets/optimized/mountain-1.webp" type="image/webp" />
          <img
            src="/assets/mountain-1.png"
            alt=""
            aria-hidden="true"
            width={1820}
            height={1020}
            loading="eager"
            decoding="async"
            fetchPriority="low"
            className="w-full h-full object-cover object-bottom"
          />
        </picture>
      </div>
    </section>
  );
};

export default ParallaxBackground;
