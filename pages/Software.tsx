
import React, { useEffect } from 'react';
import { SOFTWARE_LIST, SIMHID_GROUPS } from '../constants';

// Logo provisional de SIMHID, en la línea sobria de los demás logos (fondo gris claro,
// trazo gris, sin color de acento). Va en línea (no como <img>) para que el texto use Inter.
const SimhidLogo: React.FC = () => (
  <svg
    viewBox="0 0 240 240"
    role="img"
    aria-label="SIMHID, simulaciones hidráulicas"
    className="w-full h-auto max-h-48 relative z-10 transform group-hover:scale-105 transition-transform"
  >
    <rect width="240" height="240" fill="#eeeeee" />
    <g transform="translate(78.4 45) scale(2.6)" fill="none" stroke="#6b7280" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <path d="M16 5c4 5.6 7 9.3 7 13a7 7 0 0 1-14 0c0-3.7 3-7.4 7-13z" />
      <path d="M11.5 18.5c1.5-1.2 3-1.2 4.5 0s3 1.2 4.5 0" />
    </g>
    <text x="120" y="158" textAnchor="middle" fontFamily="Inter, sans-serif" fontSize="36" fontWeight="700" letterSpacing="2" fill="#4b5563">
      SIMHID
    </text>
    <text x="120" y="182" textAnchor="middle" fontFamily="Inter, sans-serif" fontSize="14" letterSpacing="0.5" fill="#9ca3af">
      simulaciones hidráulicas
    </text>
  </svg>
);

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

        {/* SIMHID — Simulaciones Hidráulicas: tarjeta ancha con la lista de simuladores */}
        <section
          id="simhid"
          aria-labelledby="simhid-title"
          className="md:col-span-2 scroll-mt-28 bg-white dark:bg-gray-800 rounded-2xl shadow-md overflow-hidden flex flex-col md:flex-row hover:shadow-2xl transition-all duration-500 group"
        >
          <div className="md:w-1/5 bg-gray-50 dark:bg-gray-700 flex items-center justify-center p-8 relative overflow-hidden">
            <span className="material-symbols-outlined absolute -bottom-4 -right-4 text-9xl text-gray-200 dark:text-gray-600/30 group-hover:scale-125 transition-transform duration-700">
              water_pump
            </span>
            <SimhidLogo />
          </div>
          <div className="p-8 md:w-4/5 flex flex-col justify-between">
            <div>
              <h3 id="simhid-title" className="text-2xl font-bold text-gray-900 dark:text-white mb-3 group-hover:text-swam-primary transition-colors">SIMHID</h3>
              <div className="h-1 w-12 bg-swam-primary mb-6 rounded-full"></div>
              <p className="text-gray-600 dark:text-gray-300 text-sm leading-relaxed max-w-3xl">
                Simulaciones hidráulicas para el estudio de canales abiertos y tuberías. Cada simulador muestra el esquema,
                los resultados y las ecuaciones empleadas, se usa en el navegador sin instalación y está disponible en
                español, inglés y portugués.
              </p>

              <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-x-10 gap-y-8">
                {SIMHID_GROUPS.map((group) => (
                  <div key={group.title}>
                    <h4 className="flex items-center gap-2 text-xs font-bold tracking-widest uppercase text-gray-500 dark:text-gray-400 mb-2">
                      <span className="material-symbols-outlined text-lg text-gray-400" aria-hidden="true">{group.icon}</span>
                      {group.title}
                    </h4>
                    <ul className="divide-y divide-gray-100 dark:divide-gray-700">
                      {group.tools.map((tool) => (
                        <li key={tool.id}>
                          <a
                            href={tool.url}
                            className="group/tool flex items-start gap-4 py-3 -mx-3 px-3 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors focus:outline-none focus-visible:bg-gray-50"
                          >
                            <div className="flex-1">
                              <p className="font-semibold text-gray-900 dark:text-white group-hover/tool:text-swam-primary-hover transition-colors">{tool.name}</p>
                              <p className="mt-0.5 text-sm text-gray-500 dark:text-gray-400 leading-relaxed">{tool.description}</p>
                            </div>
                            <span
                              className="material-symbols-outlined mt-0.5 text-gray-300 dark:text-gray-500 group-hover/tool:text-swam-primary group-hover/tool:translate-x-1 transition-all"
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
          </div>
        </section>
      </div>
    </div>
  );
};

export default Software;
