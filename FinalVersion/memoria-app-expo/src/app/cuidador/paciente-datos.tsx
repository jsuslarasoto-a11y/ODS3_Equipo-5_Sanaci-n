import { useRouter } from 'expo-router';
import { useState } from 'react';

import { SelectorFoto } from '@/componentes/cuidador/SelectorFoto';
import {
  Boton,
  Campo,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { NUMERO_EMERGENCIA } from '@/config';
import { actualizarPaciente } from '@/datos/api';
import { conPaciente } from '@/datos/sesion-cuidador';

export default conPaciente(function DatosPaciente({ paciente, pacienteId }) {
  const router = useRouter();
  const [foto, setFoto] = useState(paciente.foto ?? null);
  const [nombre, setNombre] = useState(paciente.nombre);
  const [telefono, setTelefono] = useState(paciente.telefono ?? '');
  const [contactoNombre, setContactoNombre] = useState(paciente.contactoPrincipal?.nombre ?? '');
  const [contactoTelefono, setContactoTelefono] = useState(paciente.contactoPrincipal?.telefono ?? '');
  const [emergencia, setEmergencia] = useState(paciente.numeroEmergencia ?? NUMERO_EMERGENCIA);
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    if (!nombre.trim()) {
      setError('Escribe el nombre.');
      return;
    }
    setGuardando(true);
    try {
      await actualizarPaciente(pacienteId, {
        foto,
        nombre: nombre.trim(),
        telefono: telefono.trim(),
        contactoPrincipal:
          contactoNombre.trim() && contactoTelefono.trim()
            ? { nombre: contactoNombre.trim(), telefono: contactoTelefono.trim() }
            : null,
        numeroEmergencia: emergencia.trim() || NUMERO_EMERGENCIA,
      });
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="PERSONA">
        <SelectorFoto nombre={nombre} foto={foto} onCambiar={setFoto} />
        <Campo etiqueta="Nombre (como le gusta que le digan)" value={nombre} onChangeText={setNombre} />
        <Campo
          etiqueta="Su teléfono"
          value={telefono}
          onChangeText={setTelefono}
          keyboardType="phone-pad"
          placeholder="Con lada, ej. +52 55 1234 5678"
        />
      </Tarjeta>
      <Tarjeta titulo="CONTACTO PRINCIPAL">
        <TextoSuave>
          Es a quien llama el botón verde de su pantalla de inicio y quien recibe la llamada al
          presionar “Necesito ayuda”.
        </TextoSuave>
        <Campo etiqueta="Nombre" value={contactoNombre} onChangeText={setContactoNombre} placeholder="Ana" />
        <Campo
          etiqueta="Teléfono"
          value={contactoTelefono}
          onChangeText={setContactoTelefono}
          keyboardType="phone-pad"
        />
      </Tarjeta>
      <Tarjeta titulo="NÚMERO DE EMERGENCIAS">
        <Campo etiqueta="Número" value={emergencia} onChangeText={setEmergencia} keyboardType="phone-pad" />
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto="Guardar" icono="content-save" onPress={guardar} cargando={guardando} />
    </PantallaCuidador>
  );
});
