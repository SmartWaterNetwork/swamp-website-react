
export enum Page {
  HOME = 'HOME',
  QUIENES_SOMOS = 'QUIÉNES SOMOS',
  EQUIPO = 'EQUIPO',
  SOFTWARE = 'SOFTWARE',
  BLOG_TECNICO = 'BLOG TÉCNICO',
  INVESTIGACION = 'INVESTIGACIÓN',
  R_ACADEMICOS = 'R. ACADÉMICOS'
}

export interface TeamMember {
  name: string;
  role: string;
  image: string;
  description: string;
  mdFile?: string;
  email?: string;
  googleScholar?: string;
  linkedin?: string;
}

export interface Software {
  id: string;
  name: string;
  description: string;
  image: string;
  icon: string;
  url?: string;
}

export interface SimhidTool {
  id: string;
  name: string;
  description: string;
  url: string;
}

export interface SimhidGroup {
  title: string;
  icon: string;
  tools: SimhidTool[];
}

export interface BlogPost {
  id: string;
  title: string;
  category: string;
  description: string;
  image: string;
  date?: string;
  contentFile?: string;
}

export interface Project {
  title: string;
  description: string;
  category: 'BUENAS PRÁCTICAS' | 'CONFERENCIAS';
  status?: string; // e.g., "FINALIZADO", "EN EJECUCIÓN"
  authors: string;
  file: string;
  image?: string;
  mdFile?: string;
  date?: string;
  tag?: string; // Specific tag like "Martes de Naturaleza"
}

export interface AcademicResource {
  title: string;
  description: string;
  image: string;
  category: string;
  isbn13?: string;
  isbn10?: string;
  authors?: string;
  year?: string;
  language?: string;
  publishedAt?: string;
  fileName?: string;
  pdfFile?: string;
  mdFile?: string;
  type?: string; // e.g., "DOUMENTOS", "PAPER"
}

export interface AcademicVideo {
  title: string;
  thumbnail: string;
  duration: string;
  category: string;
  videoUrl?: string;
  mdFile?: string;
}
