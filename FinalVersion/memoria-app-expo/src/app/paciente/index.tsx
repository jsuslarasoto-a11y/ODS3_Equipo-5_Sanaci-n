import { useRouter } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { BannerDemo } from '@/componentes/BannerDemo';
import { BotonAccion, BotonGrande } from '@/componentes/paciente/Botones';
import { BotonSOS } from '@/componentes/paciente/BotonSOS';
import { EncabezadoFecha } from '@/componentes/paciente/EncabezadoFecha';
import { Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { llamar } from '@/servicios/llamadas';
import { useAbrirDesdeNotificacion } from '@/servicios/notificaciones';
import { paciente as colores } from '@/tema';
import type { Medicamento, Toma } from '@/tipos';
import { dosisDelDia, inicioDelDia } from '@/utilidades/fechas';

export default function InicioPaciente() {
  const router = useRouter();
  const margen = useSafeAreaInsets();
  const { paciente, pacienteId, desvincular } = useSesionPaciente();
  const ahora = useAhora();
  useAbrirDesdeNotificacion();

  const { datos: medicamentos } = useColeccion<Medicamento>(
    pacienteId ? rutas.medicamentos(pacienteId) : null,
  );
  const { datos: tomas } = useColeccion<Toma>(pacienteId ? rutas.tomas(pacienteId) : null, {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const pendientes = dosisDelDia(medicamentos, tomas, ahora).filter(
    (d) => d.estado === 'toca' || d.estado === 'olvidada',
  ).length;

  if (!paciente) {
    // El cuidador desvinculó este celular o se borró el perfil.
    return (
      <View style={[estilos.fondo, estilos.centro, { paddingTop: margen.top }]}>
        <Tarjeta>
          <Text style={estilos.aviso}>Este celular ya no está conectado con la familia.</Text>
          <BotonAccion etiqueta="Conectar otra vez" icono="link-variant" onPress={desvincular} />
        </Tarjeta>
      </View>
    );
  }

  const contacto = paciente.contactoPrincipal;
  return (
    <ScrollView
      style={estilos.fondo}
      contentContainerStyle={[
        estilos.contenido,
        { paddingTop: margen.top + 12, paddingBottom: margen.bottom + 24 },
      ]}
    >
      <BannerDemo />
      <EncabezadoFecha nombre={paciente.nombre} onAjustes={() => router.push('/paciente/ajustes')} />
      <View style={estilos.cuadricula}>
        <BotonGrande
          etiqueta="Mi familia"
          icono="account-group"
          color={colores.familia}
          onPress={() => router.push('/paciente/familia')}
        />
        <BotonGrande
          etiqueta="Mis pastillas"
          icono="pill"
          color={colores.pastillas}
          insignia={pendientes}
          onPress={() => router.push('/paciente/pastillas')}
        />
        <BotonGrande
          etiqueta="Mi día"
          icono="calendar-today"
          color={colores.dia}
          onPress={() => router.push('/paciente/mi-dia')}
        />
        {contacto?.telefono ? (
          <BotonGrande
            etiqueta={`Llamar a ${contacto.nombre}`}
            icono="phone"
            color={colores.llamar}
            onPress={() => llamar(contacto.telefono)}
          />
        ) : (
          <BotonGrande
            etiqueta="¿Quién es?"
            icono="qrcode-scan"
            color={colores.llamar}
            onPress={() => router.push('/paciente/escanear')}
          />
        )}
      </View>
      <BotonSOS onActivar={() => router.push('/paciente/ayuda')} />
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  centro: { justifyContent: 'center', padding: 20 },
  contenido: { paddingHorizontal: 16, gap: 16 },
  cuadricula: { flexDirection: 'row', flexWrap: 'wrap', gap: 14 },
  aviso: { fontSize: 28, fontWeight: '700', color: colores.texto, textAlign: 'center' },
});
