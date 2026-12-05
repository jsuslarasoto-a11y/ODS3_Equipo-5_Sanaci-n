import { useRouter } from 'expo-router';

import { Avatar } from '@/componentes/Avatar';
import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import type { Familiar } from '@/tipos';

export default conPaciente(function Familia({ paciente, pacienteId, puedeEditar }) {
  const router = useRouter();
  const { datos: familiares, cargando } = useColeccion<Familiar>(rutas.familiares(pacienteId), {
    ordenarPor: 'nombre',
  });

  return (
    <PantallaCuidador>
      <TextoSuave>
        Agrega a las personas cercanas con foto y datos que ayuden a {paciente.nombre} a reconocerlas.
        Cada una tiene un código QR para imprimir y pegar junto a su foto: al escanearlo, su celular
        muestra quién es y lo dice en voz alta.
      </TextoSuave>
      {puedeEditar && (
        <Boton
          texto="Agregar familiar"
          icono="account-plus"
          onPress={() => router.push('/cuidador/familiar/nuevo')}
        />
      )}
      <Tarjeta>
        {!cargando && familiares.length === 0 ? (
          <Vacio icono="account-group-outline" texto="Todavía no hay familiares." />
        ) : (
          familiares.map((f) => (
            <Fila
              key={f.id}
              izquierda={<Avatar nombre={f.nombre} foto={f.foto} tamano={48} />}
              titulo={f.nombre}
              subtitulo={[f.parentesco, f.edad ? `${f.edad} años` : null].filter(Boolean).join(' · ')}
              derecha={
                <Boton
                  texto="QR"
                  icono="qrcode"
                  variante="secundario"
                  compacto
                  onPress={() => router.push(`/cuidador/familiar-qr/${f.id}`)}
                />
              }
              onPress={puedeEditar ? () => router.push(`/cuidador/familiar/${f.id}`) : undefined}
            />
          ))
        )}
      </Tarjeta>
    </PantallaCuidador>
  );
});
