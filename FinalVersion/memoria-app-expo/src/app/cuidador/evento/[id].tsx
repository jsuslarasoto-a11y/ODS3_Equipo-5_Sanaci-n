import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { Boton, Campo, Chips, MensajeError, PantallaCuidador, Tarjeta } from '@/componentes/cuidador/ui';
import { borrar, guardarEvento, rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { ICONOS_EVENTO } from '@/tema';
import type { Evento, IconoEvento } from '@/tipos';
import { diaISO, diaSiguiente, normalizarHora } from '@/utilidades/fechas';

const FECHA_VALIDA = /^\d{4}-\d{2}-\d{2}$/;

export default conPaciente(function EditarEvento({ pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const nuevo = id === 'nuevo';
  const { datos, cargando } = useDocumento<Evento>(nuevo ? null : `${rutas.agenda(pacienteId)}/${id}`);
  if (cargando) return <Cargando />;
  return <Formulario pacienteId={pacienteId} id={nuevo ? undefined : id} inicial={datos} />;
});

function Formulario({
  pacienteId,
  id,
  inicial,
}: {
  pacienteId: string;
  id?: string;
  inicial: Evento | null;
}) {
  const router = useRouter();
  const [titulo, setTitulo] = useState(inicial?.titulo ?? '');
  const [icono, setIcono] = useState<IconoEvento>(inicial?.icono ?? 'actividad');
  const [hora, setHora] = useState(inicial?.hora ?? '');
  const [repetir, setRepetir] = useState<Evento['repetir']>(inicial?.repetir ?? 'diario');
  const [fecha, setFecha] = useState(inicial?.fecha ?? diaISO());
  const [notas, setNotas] = useState(inicial?.notas ?? '');
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    const horaValida = normalizarHora(hora);
    if (!titulo.trim()) return setError('Escribe qué actividad es.');
    if (!horaValida) return setError('Escribe la hora como 08:00 o 17:30.');
    if (repetir === 'unaVez' && !FECHA_VALIDA.test(fecha)) {
      return setError('Escribe la fecha como AAAA-MM-DD.');
    }
    setGuardando(true);
    setError(null);
    try {
      await guardarEvento(
        pacienteId,
        {
          titulo: titulo.trim(),
          icono,
          hora: horaValida,
          repetir,
          fecha: repetir === 'unaVez' ? fecha : null,
          notas: notas.trim(),
        },
        id,
      );
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  const eliminar = async () => {
    if (!id || !(await confirmar(`¿Borrar "${titulo}"?`, 'Se quitará de su agenda.'))) return;
    await borrar(`${rutas.agenda(pacienteId)}/${id}`);
    router.back();
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="ACTIVIDAD">
        <Campo etiqueta="¿Qué es?" value={titulo} onChangeText={setTitulo} placeholder="Visita de Ana" />
        <Chips
          opciones={(Object.keys(ICONOS_EVENTO) as IconoEvento[]).map((clave) => ({
            valor: clave,
            texto: ICONOS_EVENTO[clave].nombre,
            icono: ICONOS_EVENTO[clave].icono,
          }))}
          valor={icono}
          onCambiar={setIcono}
        />
        <Campo
          etiqueta="Hora"
          value={hora}
          onChangeText={setHora}
          placeholder="17:00"
          keyboardType="numbers-and-punctuation"
          maxLength={5}
        />
        <Campo etiqueta="Notas (opcional)" value={notas} onChangeText={setNotas} placeholder="Trae galletas" />
      </Tarjeta>
      <Tarjeta titulo="¿CUÁNDO?">
        <Chips
          opciones={[
            { valor: 'diario', texto: 'Todos los días', icono: 'calendar-refresh' },
            { valor: 'unaVez', texto: 'Un día específico', icono: 'calendar' },
          ]}
          valor={repetir}
          onCambiar={setRepetir}
        />
        {repetir === 'unaVez' && (
          <>
            <Chips
              opciones={[
                { valor: diaISO(), texto: 'Hoy' },
                { valor: diaSiguiente(), texto: 'Mañana' },
              ]}
              valor={fecha}
              onCambiar={setFecha}
            />
            <Campo
              etiqueta="Fecha (AAAA-MM-DD)"
              value={fecha}
              onChangeText={setFecha}
              keyboardType="numbers-and-punctuation"
              maxLength={10}
            />
          </>
        )}
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto="Guardar" icono="content-save" onPress={guardar} cargando={guardando} />
      {id && <Boton texto="Borrar" icono="delete" variante="peligro" onPress={eliminar} />}
    </PantallaCuidador>
  );
}
