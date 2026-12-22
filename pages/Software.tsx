
import React, { useEffect } from 'react';
import { SOFTWARE_LIST, SIMHID_GROUPS } from '../constants';

const Software: React.FC = () => {
  // Al volver desde un simulador (/#simhid) se baja directo al bloque SIMHID.
  useEffect(() => {
    if (window.location.hash !== '#simhid') return;
    const timer = window.setTimeout(() => {
      document.getElementById('simhid')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 350);
    return () => window.clearTimeout(timer);
  }, []);

  return (
    <div className="max-w-7xl mx-auto px-4 py-16 animate-in fade-in slide-in-from-left-4 duration-500">
      <div className="mb-16">
        <div className="w-16 h-1 bg-swam-primary mb-4"></div>
        <h1 className="text-4xl font-bold text-gray-900 dark:text-white">Software</h1>
        <p className="mt-4 text-gray-600 dark:text-gray-400 max-w-2xl text-lg">
          Herramientas desarrolladas por el grupo de investigación SWAMP.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {SOFTWARE_LIST.map((item) => (
          <div
            key={item.id}
            className="bg-white dark:bg-gray-800 rounded-2xl shadow-md overflow-hidden flex flex-col md:flex-row hover:shadow-2xl transition-all duration-500 group"
          >
            <div className="md:w-2/5 bg-gray-50 dark:bg-gray-700 flex items-center justify-center p-8 relative overflow-hidden">
              <span className="material-symbols-outlined absolute -bottom-4 -right-4 text-9xl text-gray-200 dark:text-gray-600/30 group-hover:scale-125 transition-transform duration-700">
                {item.icon}
              </span>
              <img
                src={item.image}
                alt={item.name}
                className="w-full h-auto object-contain max-h-48 relative z-10 transform group-hover:scale-105 transition-transform"
              />
            </div>
            <div className="p-8 md:w-3/5 flex flex-col justify-between">
              <div>
                <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-swam-primary transition-colors">{item.name}</h3>
                <div className="h-1 w-12 bg-swam-primary mb-6 rounded-full"></div>
                <p className="text-gray-600 dark:text-gray-300 text-sm leading-relaxed text-justify line-clamp-6">
                  {item.description}
                </p>
              </div>
              <div className="mt-8 pt-6 border-t border-gray-100 dark:border-gray-700">
                <a
                  href={item.url || "#"}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center text-swam-primary font-bold text-sm tracking-widest hover:text-swam-primary-hover uppercase group"
                >
                  ENLACE
                  <span className="material-symbols-outlined ml-2 transform group-hover:translate-x-1 transition-transform">arrow_forward</span>
                </a>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* SIMHID — Simuladores de Hidráulica */}
      <section id="simhid" className="mt-24 scroll-mt-28" aria-labelledby="simhid-title">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-10 lg:gap-12">
          <div className="lg:col-span-4">
            <div className="w-16 h-1 bg-swam-primary mb-4"></div>
            <p className="text-xs font-bold tracking-widest uppercase text-gray-500 dark:text-gray-400">
              Simuladores de hidráulica
            </p>
            <h2 id="simhid-title" className="mt-2 text-3xl font-bold text-gray-900 dark:text-white">SIMHID</h2>
            <p className="mt-4 text-gray-600 dark:text-gray-400 leading-relaxed">
              Herramientas interactivas para el estudio de la hidráulica de canales abiertos y tuberías.
              Cada simulador muestra el esquema de la sección, los resultados y las ecuaciones empleadas,
              y se usa directamente en el navegador, sin instalación.
            </p>
            <p className="mt-6 text-sm text-gray-500 dark:text-gray-400">
              {SIMHID_GROUPS.reduce((n, g) => n + g.tools.length, 0)} simuladores · Exportación de resultados en PNG y CSV
            </p>
          </div>

          <div className="lg:col-span-8 grid grid-cols-1 md:grid-cols-2 gap-8">
            {SIMHID_GROUPS.map((group) => (
              <div key={group.title}>
                <h3 className="flex items-center gap-2 text-xs font-bold tracking-widest uppercase text-gray-900 dark:text-white mb-4">
                  <span className="material-symbols-outlined text-xl text-gray-400" aria-hidden="true">{group.icon}</span>
                  {group.title}
                </h3>
                <ul className="bg-white dark:bg-gray-800 rounded-2xl border border-gray-100 dark:border-gray-700 shadow-sm divide-y divide-gray-100 dark:divide-gray-700 overflow-hidden">
                  {group.tools.map((tool) => (
                    <li key={tool.id}>
                      <a
                        href={tool.url}
                        className="group flex items-start gap-4 p-5 hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors focus:outline-none focus-visible:bg-gray-50"
                      >
                        <div className="flex-1">
                          <p className="font-semibold text-gray-900 dark:text-white">{tool.name}</p>
                          <p className="mt-1 text-sm text-gray-600 dark:text-gray-400 leading-relaxed">{tool.description}</p>
                        </div>
                        <span
                          className="material-symbols-outlined mt-0.5 text-gray-300 dark:text-gray-500 group-hover:text-swam-primary group-hover:translate-x-1 transition-all"
                          aria-hidden="true"
                        >
                          arrow_forward
                        </span>
                      </a>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
};

export default Software;
