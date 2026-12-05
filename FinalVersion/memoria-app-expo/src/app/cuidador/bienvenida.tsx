import { useRouter } from 'expo-router';
import { useState } from 'react';

import {
  Boton,
  Campo,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { cerrarSesion, crearPaciente, unirseComoCuidador } from '@/datos/api';
import { useSesionCuidador } from '@/datos/sesion-cuidador';

/** Primer paso del cuidador: registrar a la persona que cuida o unirse con un código de invitación. */
export default function Bienvenida() {
  const router = useRouter();
  const { uid, perfil, paciente, elegirPaciente } = useSesionCuidador();
  const [nombre, setNombre] = useState('');
  const [telefono, setTelefono] = useState('');
  const [codigo, setCodigo] = useState('');
  const [ocupado, setOcupado] = useState<'crear' | 'unirse' | null>(null);
  const [error, setError] = useState<string | null>(null);

  const listo = (pacienteId: string) => {
    elegirPaciente(pacienteId);
    router.replace('/cuidador');
  };

  const crear = async () => {
    if (!uid) return;
    setOcupado('crear');
    setError(null);
    try {
      listo(await crearPaciente(uid, perfil ?? { nombre: 'Cuidador' }, { nombre, telefono }));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo registrar.');
    } finally {
      setOcupado(null);
    }
  };

  const unirse = async () => {
    if (!uid) return;
    setOcupado('unirse');
    setError(null);
    try {
      listo(await unirseComoCuidador(uid, perfil ?? { nombre: 'Cuidador' }, codigo));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo usar el código.');
    } finally {
      setOcupado(null);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="REGISTRAR A LA PERSONA QUE CUIDO">
        <TextoSuave>
          Crea su perfil. Después podrás vincular su celular y agregar familia, medicinas y agenda.
        </TextoSuave>
        <Campo etiqueta="Nombre" value={nombre} onChangeText={setNombre} placeholder="María" />
        <Campo
          etiqueta="Su teléfono (opcional)"
          value={telefono}
          onChangeText={setTelefono}
          keyboardType="phone-pad"
        />
        <Boton
          texto="Registrar"
          icono="account-plus"
          onPress={crear}
          cargando={ocupado === 'crear'}
          desactivado={!nombre.trim() || !!ocupado}
        />
      </Tarjeta>

      <Tarjeta titulo="ME INVITARON A UN EQUIPO">
        <TextoSuave>Escribe el código que te compartió otro cuidador.</TextoSuave>
        <Campo
          etiqueta="Código de invitación"
          value={codigo}
          onChangeText={(texto) => setCodigo(texto.toUpperCase())}
          autoCapitalize="characters"
          maxLength={6}
          placeholder="ABC234"
        />
        <Boton
          texto="Unirme"
          icono="account-group"
          variante="secundario"
          onPress={unirse}
          cargando={ocupado === 'unirse'}
          desactivado={codigo.length < 6 || !!ocupado}
        />
      </Tarjeta>

      <MensajeError texto={error} />
      {paciente ? (
        <Boton texto="Volver" variante="secundario" onPress={() => router.back()} />
      ) : (
        <Boton texto="Cerrar sesión" icono="logout" variante="peligro" onPress={cerrarSesion} />
      )}
    </PantallaCuidador>
  );
}
