Come funziona

Lo sfondo è composto da 3 layer:

Radial Gradient → crea la luce proveniente dall'angolo in alto a destra.
Linear Gradient → scurisce il basso sinistra.
La tua tile → viene ripetuta all'infinito.
La variabile che controlla la diffusione della luce

Questa è la più importante:

--light-size: 170%;

Più è grande, più la luce si espande.

Ad esempio:

--light-size: 80%;

luce molto concentrata

██████░░
████░░░░
██░░░░░░
--light-size: 140%;

effetto simile a Proton

████░░░░
███░░░░░
██░░░░░░
░░░░░░░░
--light-size:220%;

luce estremamente diffusa

██░░░░░░
░░░░░░░░
░░░░░░░░
░░░░░░░░
Intensità della luce
--light-opacity:0.30;

Prova:

0.15

quasi invisibile

oppure

0.45

molto evidente.

Quanto è scuro il basso sinistra
--dark-opacity:0.45;

Aumentando:

0.60

l'angolo basso sinistro diventa molto più profondo.

Spostare la luce

La luce nasce qui:

--light-x:100%;
--light-y:0%;

Puoi spostarla ad esempio leggermente fuori schermo:

--light-x:120%;
--light-y:-10%;

ottenendo un'illuminazione ancora più naturale.

Per ottenere un effetto praticamente indistinguibile da Proton Authenticator, si può fare un ulteriore passo: utilizzare due gradienti radiali sovrapposti (uno molto ampio e uno piccolo e intenso), in modo da simulare il "glow" morbido che Proton usa nelle sue applicazioni desktop. Il risultato è notevolmente più realistico rispetto a un singolo gradiente.