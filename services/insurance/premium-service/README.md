# premium-service

Calcola il premio delle polizze (porta 8103). Non salva niente e non chiama altri servizi.

- `POST /calculate-esa`: asteroidi della risk list ESA, su una data (`exact`) o su tutto l'intervallo (`cum`)
- `POST /calculate-nasa`: tutti i passaggi ravvicinati in un periodo

## Formula

```
premio = max(premio minimo, P^0.3 * massimale) + costo del capitale
```

- `P` è la probabilità che l'impatto colpisca il bene assicurato: probabilità di impatto per la parte di
  superficie terrestre danneggiata, che dipende dall'energia dell'asteroide e dal tipo di copertura.
- L'esponente 0.3 alza le probabilità, che altrimenti sarebbero troppo piccole per dare un premio sensato.
- Per l'ESA il costo del capitale è `massimale * (0.01% + 4.20% * 10^PS)` all'anno, scontato al 4.2%
  (`PS` = scala Palermo).
- La NASA non dà una probabilità di impatto, quindi la stimiamo dalla distanza di passaggio.

I valori sono in `app/core/config.py`. I premi sono inventati.
