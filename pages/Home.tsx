
import React, { useState, useEffect } from 'react';

// Tiempo que se muestra cada imagen antes de pasar a la siguiente.
const SLIDE_MS = 6000;

// fit "cover": la foto llena todo el ancho y se recorta arriba/abajo (para fotos de ambiente).
// Sin fit: la imagen se ve completa y los lados se rellenan con la misma imagen desenfocada.
// position: qué parte de la foto se conserva al recortar (object-position de CSS).
type Slide = { image: string; title: string; description: string; alt?: string; fit?: 'cover'; position?: string };

const SLIDES: Slide[] = [
  {
    image: "/assets/hero/slide-1.jpg",
    title: "Smart Water Network Team",
    description: "Investigadores dedicados a la gestión inteligente del agua en la UTPL.",
    // Se recorta solo por abajo (piernas): el borde superior de la foto, con las cabezas, nunca se corta.
    fit: "cover",
    position: "center top"
  },
  {
    image: "/assets/hero/slide-2.jpg",
    /*title: "Oportunidades de Investigación",
    description: "Únete a nuestro equipo y participa en proyectos de innovación hídrica."*/
    title: "",
    description: "",
    alt: "¿Tienes una opción de investigación conjunta? Escríbenos a través del enlace o del código QR."
  },
  {
    image: "/assets/hero/slide-3.jpg",
    title: "Tecnología de Medición",
    description: "Equipamiento avanzado para experimentos y monitoreo en tiempo real.",
    fit: "cover"
  },
  {
    image: "https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&q=80&w=1600",
    title: "Investigación de vanguardia",
    description: "Desarrollando soluciones inteligentes para la gestión del agua.",
    fit: "cover",
    position: "center 45%"
  }/*,
  {
    image: "https://images.unsplash.com/photo-1544377193-33dcf4d68fb5?auto=format&fit=crop&q=80&w=1200",
    title: "Tecnología y Sostenibilidad",
    description: "Integrando sensores y análisis de datos en tiempo real."
  }*/
];

const Home: React.FC = () => {
  const [currentSlide, setCurrentSlide] = useState(0);
  // Pausa elegida por el usuario con el botón. Si el sistema pide menos movimiento, arranca en pausa.
  const [paused, setPaused] = useState(
    () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
  );
  // Pausa temporal mientras el puntero o el foco del teclado están sobre el carrusel.
  const [hovered, setHovered] = useState(false);
  const [focused, setFocused] = useState(false);
  const stopped = paused || hovered || focused;

  // Un temporizador por imagen: al cambiar de imagen a mano, la cuenta vuelve a empezar.
  useEffect(() => {
    if (stopped) return;
    const timer = window.setTimeout(() => {
      setCurrentSlide((prev) => (prev + 1) % SLIDES.length);
    }, SLIDE_MS);
    return () => window.clearTimeout(timer);
  }, [currentSlide, stopped]);

  const nextSlide = () => setCurrentSlide((prev) => (prev + 1) % SLIDES.length);
  const prevSlide = () => setCurrentSlide((prev) => (prev - 1 + SLIDES.length) % SLIDES.length);

  return (
    <div className="animate-in fade-in duration-700">
      {/* Carrusel principal: la altura sigue la proporción de las imágenes (2,8:1), con un mínimo
          para celulares y un máximo para pantallas anchas. Cada imagen llena el ancho o se ve
          completa según su fit (ver SLIDES). */}
      <section
        aria-roledescription="carrusel"
        aria-label="Imágenes destacadas"
        className="relative w-full h-[clamp(160px,35.7vw,560px)] overflow-hidden bg-gray-900 group"
        onMouseEnter={() => setHovered(true)}
        onMouseLeave={() => setHovered(false)}
        onFocus={() => setFocused(true)}
        onBlur={(e) => {
          if (!e.currentTarget.contains(e.relatedTarget as Node | null)) setFocused(false);
        }}
      >
        <div
          className="flex transition-transform duration-700 ease-in-out h-full motion-reduce:transition-none"
          style={{ transform: `translateX(-${currentSlide * 100}%)` }}
          aria-live={stopped ? 'polite' : 'off'}
        >
          {SLIDES.map((slide, idx) => (
            <div
              key={idx}
              role="group"
              aria-roledescription="imagen"
              aria-label={`${idx + 1} de ${SLIDES.length}`}
              aria-hidden={idx !== currentSlide}
              className="min-w-full h-full relative overflow-hidden"
            >
              {slide.fit !== 'cover' && (
                <img
                  src={slide.image}
                  alt=""
                  aria-hidden="true"
                  className="absolute inset-0 w-full h-full object-cover scale-125 blur-2xl brightness-90 saturate-125"
                />
              )}
              <img
                src={slide.image}
                alt={slide.alt || slide.title}
                style={slide.position ? { objectPosition: slide.position } : undefined}
                className={
                  slide.fit === 'cover'
                    ? 'relative w-full h-full object-cover'
                    : // Mide lo mismo que la imagen visible; en pantallas anchas (donde aparecen los lados)
                      // sus bordes se funden con el relleno.
                      'relative block mx-auto h-full w-auto max-w-full object-contain min-[1600px]:[mask-image:linear-gradient(to_right,transparent,black_4%,black_96%,transparent)]'
                }
              />
              {slide.title && (
                // En celular el título va abajo, sobre un degradado, para no tapar los rostros.
                <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/10 to-transparent sm:bg-none sm:bg-black/40 flex flex-col items-center justify-end sm:justify-center text-center px-14 pb-8 sm:py-4 sm:px-20">
                  <div className="max-w-3xl">
                    <h2 className="text-lg sm:text-4xl md:text-5xl font-extrabold text-white sm:mb-4 drop-shadow-md">
                      {slide.title}
                    </h2>
                    <p className="hidden sm:block sm:text-xl text-gray-200 drop-shadow-sm">
                      {slide.description}
                    </p>
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>

        {/* Flechas: siempre visibles en pantallas táctiles; en escritorio aparecen al pasar el puntero */}
        <button
          type="button"
          onClick={prevSlide}
          aria-label="Imagen anterior"
          className="absolute left-3 sm:left-4 top-1/2 -translate-y-1/2 w-10 h-10 sm:w-12 sm:h-12 bg-red-600 rounded-full flex items-center justify-center text-white md:opacity-0 md:group-hover:opacity-100 focus-visible:opacity-100 transition-opacity hover:bg-red-700 shadow-lg"
        >
          <span className="material-icons" aria-hidden="true">chevron_left</span>
        </button>
        <button
          type="button"
          onClick={nextSlide}
          aria-label="Imagen siguiente"
          className="absolute right-3 sm:right-4 top-1/2 -translate-y-1/2 w-10 h-10 sm:w-12 sm:h-12 bg-red-600 rounded-full flex items-center justify-center text-white md:opacity-0 md:group-hover:opacity-100 focus-visible:opacity-100 transition-opacity hover:bg-red-700 shadow-lg"
        >
          <span className="material-icons" aria-hidden="true">chevron_right</span>
        </button>

        {/* Puntos de paginación */}
        <div className="absolute bottom-3 sm:bottom-6 left-1/2 -translate-x-1/2 flex gap-3">
          {SLIDES.map((_, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => setCurrentSlide(idx)}
              aria-label={`Ir a la imagen ${idx + 1}`}
              aria-current={currentSlide === idx}
              className={`w-3 h-3 rounded-full transition-all ${currentSlide === idx ? 'bg-swam-primary scale-125' : 'bg-white/50 hover:bg-white'
                }`}
            />
          ))}
        </div>

        {/* Pausa / reanudar */}
        <button
          type="button"
          onClick={() => setPaused((p) => !p)}
          aria-label={paused ? 'Reanudar el carrusel' : 'Pausar el carrusel'}
          title={paused ? 'Reanudar' : 'Pausar'}
          className="absolute bottom-2 right-3 sm:bottom-4 sm:right-4 w-9 h-9 rounded-full bg-black/50 hover:bg-black/70 text-white flex items-center justify-center transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-swam-primary"
        >
          <span className="material-symbols-outlined text-xl" aria-hidden="true">{paused ? 'play_arrow' : 'pause'}</span>
        </button>
      </section>

      {/* Feature Cards Section - Adjusted for centered pattern from reference */}
      <section className="bg-gray-100 dark:bg-gray-800/50 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-12">
            <div className="flex flex-col items-center text-center">
              <div className="w-16 h-1 bg-swam-primary mb-6"></div>
              <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-6 uppercase tracking-tight">
                Recopilación y el uso de datos
              </h3>
              <p className="text-gray-500 dark:text-gray-400 text-sm leading-relaxed px-4">
                Operaciones de la red de agua ofrecen la promesa de mejores operaciones a través de un mejor conocimiento y un control más estricto de los activos extensos y complejos de la red. La industria del agua no es tradicionalmente una de las primeras en adoptar rápidamente estas soluciones, pero se está adaptando rápidamente a esta nueva necesidad.
              </p>
            </div>

            <div className="flex flex-col items-center text-center">
              <div className="w-16 h-1 bg-swam-primary mb-6"></div>
              <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-6 uppercase tracking-tight">
                Redes inteligentes de agua en capas
              </h3>
              <p className="text-gray-500 dark:text-gray-400 text-sm leading-relaxed px-4">
                como cualquier ecosistema de datos, a partir de sensores, control remoto y fuentes de datos empresariales, a través de la recopilación de datos y comunicaciones, gestión y visualización de datos, y hasta fusión y análisis de datos. Este último cubre muchas categorías, desde soporte de decisiones, automatización hasta soluciones analíticas.
              </p>
            </div>

            <div className="flex flex-col items-center text-center">
              <div className="w-16 h-1 bg-swam-primary mb-6"></div>
              <h3 className="text-xl font-bold text-gray-900 dark:text-white mb-6 uppercase tracking-tight">
                Soluciones de Smart Water Network
              </h3>
              <p className="text-gray-500 dark:text-gray-400 text-sm leading-relaxed px-4">
                Mejoran la <span className="font-bold text-gray-700 dark:text-white">eficiencia, la longevidad y la confiabilidad</span> de la red física de agua subyacente al medir, recopilar, analizar y actuar mejor en una amplia gama de eventos de la red. Esto puede tomar forma en diferentes fases del proceso de servicios públicos, como la supervisión y automatización en tiempo real, la preparación operativa o la planificación de la red.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Intro Section */}
      <section className="py-20 bg-white dark:bg-gray-900">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="mb-10">
            <span className="block w-12 h-1 bg-swam-primary mb-4"></span>
            <h2 className="text-4xl font-extrabold text-gray-900 dark:text-white tracking-tight">Bienvenido a Smart Water Network</h2>
          </div>
          <div className="space-y-6 text-lg text-gray-600 dark:text-gray-300 leading-relaxed text-justify">
            <p>
              El Laboratorio de Gestión Inteligente del Agua (Smart Water Network - SWAM) ha sido desarrollado como una herramienta para la educación e investigación en Gestión del Agua. Esta herramienta, interactiva, de acceso libre, permite realizar "Experimentos Virtuales" sin el uso directo de software especializado en simulación del agua.
            </p>
            <p>
              En los experimentos virtuales se describe completamente, el fundamento teórico, objetivos y procedimientos de cada experimento.
            </p>
            <p>
              Espero que disfrute de una grata experiencia en nuestro Laboratorio Virtual. El SWAM actualmente se encuentra en desarrollo. Por favor reporte todos los comentarios, errores, y sugerencias a <a className="text-swam-primary font-bold hover:underline" href="mailto:hmbenavides@utpl.edu.ec">hmbenavides@utpl.edu.ec</a>.
            </p>

            <div className="mt-8 p-6 bg-gray-50 dark:bg-gray-800/50 border-l-4 border-gray-300 dark:border-gray-700 italic text-sm">
              Advertencia: La UTPL o los autores, no se responsabilizan por los errores o mala interpretación, en la información generada en el SWAM.
            </div>

            <div className="mt-10">
              <p className="font-bold text-xl text-gray-900 dark:text-white">Holger Benavides</p>
              <p className="text-gray-500 uppercase text-xs tracking-widest font-bold">Departamento de Ingeniería Civil - UTPL</p>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
};

export default Home;
