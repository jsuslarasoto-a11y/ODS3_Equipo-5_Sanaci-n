import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';

import { Avatar } from '@/componentes/Avatar';
import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave } from '@/componentes/cuidador/ui';
import { MODO_DEMO } from '@/config';
import { cerrarSesion, rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { llamar } from '@/servicios/llamadas';
import { cuidador as colores } from '@/tema';
import { ROLES, type Miembro } from '@/tipos';

const nombreRol = (rol: Miembro['rol']) => ROLES.find((r) => r.valor === rol)?.nombre ?? rol;

export default conPaciente(function Mas({
  paciente,
  pacienteId,
  pacientes,
  uid,
  rol,
  puedeEditar,
  elegirPaciente,
}) {
  const router = useRouter();
  const { datos: equipo } = useColeccion<Miembro>(rutas.equipo(pacienteId), { ordenarPor: 'nombre' });

  return (
    <PantallaCuidador>
      <Tarjeta titulo="PACIENTE">
        <Fila
          izquierda={<Avatar nombre={paciente.nombre} foto={paciente.foto} tamano={48} />}
          titulo={paciente.nombre}
          subtitulo={`Tu rol: ${rol ? nombreRol(rol) : '—'}`}
          onPress={puedeEditar ? () => router.push('/cuidador/paciente-datos') : undefined}
        />
        <Fila
          izquierda={
            <MaterialCommunityIcons
              name={paciente.dispositivoUid ? 'cellphone-check' : 'cellphone-link'}
              size={26}
              color={paciente.dispositivoUid ? colores.exito : colores.aviso}
            />
          }
          titulo="Celular del paciente"
          subtitulo={paciente.dispositivoUid ? 'Vinculado' : 'Sin vincular'}
          onPress={puedeEditar ? () => router.push('/cuidador/vincular-celular') : undefined}
        />
        <Fila
          izquierda={<MaterialCommunityIcons name="notebook-outline" size={26} color={colores.primario} />}
          titulo="Bitácora"
          subtitulo="Notas compartidas entre cuidadores"
          onPress={() => router.push('/cuidador/bitacora')}
        />
      </Tarjeta>

      <Tarjeta titulo="EQUIPO DE CUIDADO">
        {equipo.map((miembro) => (
          <Fila
            key={miembro.id}
            izquierda={<Avatar nombre={miembro.nombre} tamano={40} />}
            titulo={miembro.id === uid ? `${miembro.nombre} (tú)` : miembro.nombre}
            subtitulo={nombreRol(miembro.rol)}
            derecha={
              miembro.id !== uid && miembro.telefono ? (
                <Boton
                  texto="Llamar"
                  icono="phone"
                  variante="secundario"
                  compacto
                  onPress={() => llamar(miembro.telefono!)}
                />
              ) : undefined
            }
          />
        ))}
        {puedeEditar && (
          <Boton
            texto="Invitar a alguien"
            icono="account-plus"
            variante="secundario"
            onPress={() => router.push('/cuidador/invitar')}
          />
        )}
      </Tarjeta>

      {pacientes.length > 1 && (
        <Tarjeta titulo="CAMBIAR DE PACIENTE">
          {pacientes
            .filter((p) => p.id !== pacienteId)
            .map((p) => (
              <Fila
                key={p.id}
                izquierda={<Avatar nombre={p.nombre} foto={p.foto} tamano={40} />}
                titulo={p.nombre}
                onPress={() => elegirPaciente(p.id)}
              />
            ))}
        </Tarjeta>
      )}

      <Boton
        texto="Cuidar a otra persona"
        icono="account-multiple-plus"
        variante="secundario"
        onPress={() => router.push('/cuidador/bienvenida')}
      />
      {MODO_DEMO ? (
        <TextoSuave>En modo demostración no hay cuentas: configura Firebase para iniciar sesión.</TextoSuave>
      ) : (
        <Boton texto="Cerrar sesión" icono="logout" variante="peligro" onPress={cerrarSesion} />
      )}
    </PantallaCuidador>
  );
});
