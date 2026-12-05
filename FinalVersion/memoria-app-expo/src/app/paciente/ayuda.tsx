import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, StyleSheet, Text } from 'react-native';

import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { NUMERO_EMERGENCIA } from '@/config';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { pedirAyuda } from '@/servicios/emergencia';
import { llamar } from '@/servicios/llamadas';
import { decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';

type Estado = 'enviando' | 'enviado' | 'error';

/** Se abre al soltar el botón de emergencia: avisa a la familia y ofrece llamar. */
export default function Ayuda() {
  const router = useRouter();
  const { paciente, pacienteId } = useSesionPaciente();
  const [estado, setEstado] = useState<Estado>('enviando');
  const iniciado = useRef(false);
  const contacto = paciente?.contactoPrincipal;
  const numeroEmergencia = paciente?.numeroEmergencia || NUMERO_EMERGENCIA;

  useEffect(() => {
    if (iniciado.current || !paciente || !pacienteId) return;
    iniciado.current = true;
    decir('No te preocupes. Estoy avisando a tu familia.');
    pedirAyuda(pacienteId, paciente)
      .then(() => {
        setEstado('enviado');
        decir('Tu familia ya sabe que necesitas ayuda.');
        // Abre el marcador con el número listo; la persona solo tiene que tocar llamar.
        if (contacto?.telefono) setTimeout(() => llamar(contacto.telefono), 2500);
      })
      .catch((error) => {
        console.warn('No se pudo enviar la alerta:', error);
        setEstado('error');
        decir('No pude avisar por internet. Toca el botón verde para llamar.');
      });
  }, [paciente, pacienteId, contacto]);

  return (
    <Pantalla volver={false}>
      <Tarjeta color={estado === 'error' ? colores.sos : colores.exito} estilo={estilos.centro}>
        {estado === 'enviando' ? (
          <ActivityIndicator size="large" color={colores.sos} />
        ) : (
          <MaterialCommunityIcons
            name={estado === 'enviado' ? 'check-circle' : 'wifi-off'}
            size={80}
            color={estado === 'enviado' ? colores.exito : colores.sos}
          />
        )}
        <Text style={estilos.titulo}>
          {estado === 'enviando' && 'Avisando a tu familia…'}
          {estado === 'enviado' && 'Tu familia ya sabe que necesitas ayuda'}
          {estado === 'error' && 'No se pudo avisar por internet'}
        </Text>
        <Text style={estilos.texto}>Quédate donde estás. Ya vienen a ayudarte.</Text>
      </Tarjeta>

      {!!contacto?.telefono && (
        <BotonAccion
          etiqueta={`Llamar a ${contacto.nombre}`}
          icono="phone"
          color={colores.llamar}
          onPress={() => llamar(contacto.telefono)}
        />
      )}
      <BotonAccion
        etiqueta={`Llamar al ${numeroEmergencia}`}
        icono="ambulance"
        color={colores.sos}
        contorno
        onPress={() => llamar(numeroEmergencia)}
      />
      <BotonAccion
        etiqueta="Volver al inicio"
        icono="home"
        color={colores.textoSuave}
        contorno
        onPress={() => router.replace('/paciente')}
      />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  centro: { alignItems: 'center', paddingVertical: 28 },
  titulo: { fontSize: 32, fontWeight: '900', color: colores.texto, textAlign: 'center' },
  texto: { fontSize: 24, color: colores.textoSuave, textAlign: 'center' },
});
