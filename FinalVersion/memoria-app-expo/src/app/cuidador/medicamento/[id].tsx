import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';
import { Pressable, StyleSheet, Switch, Text, View } from 'react-native';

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
import { borrar, guardarMedicamento, rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Medicamento } from '@/tipos';
import { aMinutos, horaAmigable, normalizarHora } from '@/utilidades/fechas';

const HORAS_COMUNES = ['08:00', '14:00', '20:00', '22:00'];

export default conPaciente(function EditarMedicamento({ pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const nuevo = id === 'nuevo';
  const { datos, cargando } = useDocumento<Medicamento>(
    nuevo ? null : `${rutas.medicamentos(pacienteId)}/${id}`,
  );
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
  inicial: Medicamento | null;
}) {
  const router = useRouter();
  const [foto, setFoto] = useState(inicial?.foto ?? null);
  const [nombre, setNombre] = useState(inicial?.nombre ?? '');
  const [dosis, setDosis] = useState(inicial?.dosis ?? '');
  const [horarios, setHorarios] = useState<string[]>(inicial?.horarios ?? []);
  const [horaNueva, setHoraNueva] = useState('');
  const [indicaciones, setIndicaciones] = useState(inicial?.indicaciones ?? '');
  const [activo, setActivo] = useState(inicial?.activo ?? true);
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const agregarHora = (texto: string) => {
    const hora = normalizarHora(texto);
    if (!hora) {
      setError('Escribe la hora como 08:00 o 20:30.');
      return;
    }
    setError(null);
    setHorarios((actuales) =>
      [...new Set([...actuales, hora])].sort((a, b) => aMinutos(a) - aMinutos(b)),
    );
    setHoraNueva('');
  };

  const guardar = async () => {
    if (!nombre.trim() || horarios.length === 0) {
      setError('Falta el nombre o al menos un horario.');
      return;
    }
    setGuardando(true);
    setError(null);
    try {
      await guardarMedicamento(
        pacienteId,
        {
          nombre: nombre.trim(),
          dosis: dosis.trim(),
          horarios,
          indicaciones: indicaciones.trim(),
          foto,
          activo,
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
    if (!id || !(await confirmar(`¿Borrar ${nombre}?`, 'Se quitarán sus recordatorios.'))) return;
    await borrar(`${rutas.medicamentos(pacienteId)}/${id}`);
    router.back();
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="FOTO DE LA PASTILLA O LA CAJA">
        <TextoSuave>Ayuda a que la persona reconozca cuál tomar.</TextoSuave>
        <SelectorFoto nombre={nombre} foto={foto} onCambiar={setFoto} />
      </Tarjeta>
      <Tarjeta titulo="MEDICAMENTO">
        <Campo etiqueta="Nombre" value={nombre} onChangeText={setNombre} placeholder="Donepezilo" />
        <Campo etiqueta="Dosis" value={dosis} onChangeText={setDosis} placeholder="1 tableta de 10 mg" />
        <Campo
          etiqueta="Indicaciones"
          value={indicaciones}
          onChangeText={setIndicaciones}
          placeholder="Con el desayuno"
        />
        <View style={estilos.fila}>
          <Text style={estilos.etiqueta}>Recordatorios activos</Text>
          <Switch value={activo} onValueChange={setActivo} />
        </View>
      </Tarjeta>
      <Tarjeta titulo="HORARIOS">
        {horarios.length === 0 && <TextoSuave>Agrega al menos una hora.</TextoSuave>}
        {horarios.map((hora) => (
          <View key={hora} style={estilos.fila}>
            <Text style={estilos.hora}>{horaAmigable(hora)}</Text>
            <Pressable
              onPress={() => setHorarios((actuales) => actuales.filter((h) => h !== hora))}
              accessibilityRole="button"
              accessibilityLabel={`Quitar ${hora}`}
              hitSlop={10}
            >
              <MaterialCommunityIcons name="close-circle" size={24} color={colores.peligro} />
            </Pressable>
          </View>
        ))}
        <Chips
          opciones={HORAS_COMUNES.map((h) => ({ valor: h, texto: h }))}
          valor={null}
          onCambiar={agregarHora}
        />
        <View style={estilos.fila}>
          <View style={estilos.flex}>
            <Campo
              etiqueta="Otra hora"
              value={horaNueva}
              onChangeText={setHoraNueva}
              placeholder="20:30"
              keyboardType="numbers-and-punctuation"
              maxLength={5}
            />
          </View>
          <Boton texto="Agregar" compacto variante="secundario" onPress={() => agregarHora(horaNueva)} />
        </View>
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto="Guardar" icono="content-save" onPress={guardar} cargando={guardando} />
      {id && <Boton texto="Borrar" icono="delete" variante="peligro" onPress={eliminar} />}
    </PantallaCuidador>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', gap: 10 },
  flex: { flex: 1 },
  etiqueta: { fontSize: 15, fontWeight: '700', color: colores.texto, alignSelf: 'center' },
  hora: { fontSize: 17, fontWeight: '700', color: colores.texto },
});
