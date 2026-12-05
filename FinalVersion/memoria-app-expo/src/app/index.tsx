import { Redirect } from 'expo-router';

import { VARIANTE } from '@/config';

export default function Entrada() {
  return <Redirect href={VARIANTE === 'cuidador' ? '/cuidador' : '/paciente'} />;
}
