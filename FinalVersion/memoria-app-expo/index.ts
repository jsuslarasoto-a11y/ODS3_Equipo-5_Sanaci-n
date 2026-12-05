// La tarea de ubicación en segundo plano debe registrarse antes que todo lo demás,
// porque Android puede despertar la app solo para ejecutarla.
import './src/servicios/tareas';
import 'expo-router/entry';
