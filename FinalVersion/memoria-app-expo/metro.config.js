const path = require('path');
const { getDefaultConfig } = require('expo/metro-config');
const { FileStore } = require('metro-cache');

const config = getDefaultConfig(__dirname);

// Las dos apps comparten código, pero no la caché de Metro: si no, al correr ambas a la vez
// la configuración de una variante (por ejemplo extra.variante) se cuela en la otra.
const variante = process.env.APP_VARIANT === 'cuidador' ? 'cuidador' : 'paciente';
config.cacheStores = [
  new FileStore({ root: path.join(__dirname, 'node_modules', '.cache', 'metro', variante) }),
];

module.exports = config;
