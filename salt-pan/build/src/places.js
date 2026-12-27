/* the places for the map: name, where, what (for its mark), and 1 for the ones the whole map names.
   (JUMP to THE LAGOON lands in the middle of it: MLV_IN) */
const ML_PLACES=[['THE BEACH CAMP',0,650,'camp',1],['THE LAGOON',440,-265,'water',1],['THE PALM ROAD',-560,60,'trail',1],['THE JUMP DUNES',500,420,'sand',1],['THE SANDBAR',-727,-222,'sand',1],
  ['RED GUMBO',-340,640,'hole',1],['CHOCOLATE SOUP',-560,610,'hole'],['THE BLACK BOG',40,-215,'bog'],['THE RUT FIELD',185,400,'hole'],['MUD HOLE',-172,556,'hole'],
  ['THE LOWER FORD',-26,146,'ford'],['THE PASS',652,-404,'ford'],['THE GREAT BAY',-520,-420,'water',1],['THE SPIT',-440,-690,'sand']];
/* and out on the flats, past the square that has soil today: name, where, which way to go, what is said there */
const SP_FAR=[['SKIM THE PAN',-1500,900,1.374,'THE PAN: A HAND OF WATER OVER FIRM SAND, A MILE OF IT. HIT IT FAST AND IT SKIPS'],
  ['TOP SPEED',1080,-560,2.225,'TOP SPEED: THREE QUARTERS OF A MILE OF DRY SALT CRUST. YOUR BEST OUT HERE IS KEPT, CAR BY CAR'],
  ['THE BLUE MUD',SP_GLOW.u,SP_GLOW.v,1.571,'THE BLUE MUD: COME BACK AT NIGHT']];
