/** "+3 puntos para la tienda" (fase 8a): lo que sube el saldo con la práctica. */

import { Coins } from 'lucide-react';

export function PuntosTienda({ puntos }: { puntos?: number }) {
  if (!puntos) return null;
  return (
    <p className="flex items-center justify-center gap-2 text-2xl font-semibold text-amber-700" data-testid="puntos-tienda">
      <Coins className="h-7 w-7" aria-hidden />
      +{puntos} {puntos === 1 ? 'punto' : 'puntos'} para la tienda
    </p>
  );
}
