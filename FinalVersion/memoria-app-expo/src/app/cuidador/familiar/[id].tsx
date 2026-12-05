import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { SelectorFoto } from '@/componentes/cuidador/SelectorFoto';
import {
  Boton,
  Campo,
  Chips,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { borrar, guardarFamiliar, rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import type { Familiar } from '@/tipos';

const PARENTESCOS = [
  'Hija',
  'Hijo',
  'Esposa',
  'Esposo',
  'Nieta',
  'Nieto',
  'Hermana',
  'Hermano',
  'Sobrina',
  'Sobrino',
  'Amiga',
  'Amigo',
  'Vecina',
  'Vecino',
  'Médico',
  'Cuidadora',
];

export default conPaciente(function EditarFamiliar({ paciente, pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const nuevo = id === 'nuevo';
  const { datos, cargando } = useDocumento<Familiar>(nuevo ? null : `${rutas.familiares(pacienteId)}/${id}`);
  if (cargando) return <Cargando />;
  return (
    <Formulario
      pacienteId={pacienteId}
      nombrePaciente={paciente.nombre}
      id={nuevo ? undefined : id}
      inicial={datos}
    />
  );
});

function Formulario({
  pacienteId,
  nombrePaciente,
  id,
  inicial,
}: {
  pacienteId: string;
  nombrePaciente: string;
  id?: string;
  inicial: Familiar | null;
}) {
  const router = useRouter();
  const [foto, setFoto] = useState(inicial?.foto ?? null);
  const [nombre, setNombre] = useState(inicial?.nombre ?? '');
  const [parentesco, setParentesco] = useState(inicial?.parentesco ?? '');
  const [edad, setEdad] = useState(inicial?.edad ? String(inicial.edad) : '');
  const [telefono, setTelefono] = useState(inicial?.telefono ?? '');
  const [notas, setNotas] = useState(inicial?.notas ?? '');
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    if (!nombre.trim()) {
      setError('Escribe el nombre.');
      return;
    }
    setGuardando(true);
    setError(null);
    try {
      const edadNumero = parseInt(edad, 10);
      const guardadoId = await guardarFamiliar(
        pacienteId,
        {
          nombre: nombre.trim(),
          parentesco: parentesco.trim(),
          edad: Number.isFinite(edadNumero) ? edadNumero : null,
          telefono: telefono.trim(),
          notas: notas.trim(),
          foto,
        },
        id,
      );
      // Al crear a alguien nuevo se pasa directo a su código QR para imprimirlo.
      if (id) router.back();
      else router.replace(`/cuidador/familiar-qr/${guardadoId}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  const eliminar = async () => {
    if (!id || !(await confirmar(`¿Borrar a ${nombre}?`, 'Su código QR dejará de funcionar.'))) return;
    await borrar(`${rutas.familiares(pacienteId)}/${id}`);
    router.back();
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="FOTO">
        <TextoSuave>Una foto de frente, reciente y con buena luz es la más fácil de reconocer.</TextoSuave>
        <SelectorFoto nombre={nombre} foto={foto} onCambiar={setFoto} />
      </Tarjeta>
      <Tarjeta titulo="DATOS">
        <Campo etiqueta="Nombre" value={nombre} onChangeText={setNombre} placeholder="Ana" />
        <Campo
          etiqueta={`¿Qué es de ${nombrePaciente}?`}
          value={parentesco}
          onChangeText={setParentesco}
          placeholder="Hija"
        />
        <Chips
          opciones={PARENTESCOS.map((p) => ({ valor: p, texto: p }))}
          valor={parentesco}
          onCambiar={setParentesco}
        />
        <Campo etiqueta="Edad" value={edad} onChangeText={setEdad} keyboardType="number-pad" maxLength={3} />
        <Campo
          etiqueta="Teléfono (para que pueda llamarle)"
          value={telefono}
          onChangeText={setTelefono}
          keyboardType="phone-pad"
        />
        <Campo
          etiqueta="Datos que le ayuden a recordar"
          value={notas}
          onChangeText={setNotas}
          multiline
          placeholder="Vive cerca y te visita los domingos. Le encanta cocinar contigo."
        />
        <TextoSuave>Todo esto se le lee en voz alta al abrir la ficha.</TextoSuave>
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto={id ? 'Guardar cambios' : 'Guardar y crear QR'} icono="content-save" onPress={guardar} cargando={guardando} />
      {id && <Boton texto="Borrar" icono="delete" variante="peligro" onPress={eliminar} />}
    </PantallaCuidador>
  );
}
