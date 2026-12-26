"""Hasła dla fetch_slides.py."""


def _pairs(text: str) -> dict:
    """'odpowiedź=Artykuł; odpowiedź=Artykuł' -> słownik"""
    return dict(tuple(x.strip() for x in p.split("=")) for p in text.replace("\n", " ").split(";") if p.strip())


# odpowiedź -> artykuł w angielskiej Wikipedii (z przedrostkiem pl: w polskiej), z którego bierzemy główne zdjęcie
WIKI = {k: _pairs(v) for k, v in {
    "Rasy psów": """
        labrador=Labrador Retriever; owczarek niemiecki=German Shepherd; mops=Pug; jamnik=Dachshund; husky=Siberian Husky;
        buldog francuski=French Bulldog; buldog angielski=Bulldog; beagle=Beagle; dalmatyńczyk=Dalmatian dog; rottweiler=Rottweiler;
        doberman=Dobermann; bokser=Boxer (dog breed); chihuahua=Chihuahua (dog breed); york=Yorkshire Terrier; border collie=Border Collie;
        golden retriever=Golden Retriever; shiba inu=Shiba Inu; akita=Akita (dog breed); pudel=Poodle; bernardyn=St. Bernard (dog breed);
        chow chow=Chow Chow; shar pei=Shar Pei; corgi=Pembroke Welsh Corgi; berneński pies pasterski=Bernese Mountain Dog;
        cocker spaniel=English Cocker Spaniel; chart afgański=Afghan Hound; samojed=Samoyed dog; maltańczyk=Maltese dog;
        szpic miniaturowy pomeranian=Pomeranian dog; bulterier=Bull Terrier; basset=Basset Hound; west highland white terrier=West Highland White Terrier""",
    "Owoce i warzywa": """
        ananas=Pineapple; mango=Mango; papaja=Papaya; granat=Pomegranate; liczi=Lychee; karambola=Carambola; pitaja smoczy owoc=Pitaya;
        kiwi=Kiwifruit; awokado=Avocado; marakuja=Passion fruit; figa=Fig; persymona kaki=Persimmon; kumkwat=Kumquat; rambutan=Rambutan;
        durian=Durian; pigwa=Quince; agrest=Gooseberry; brokuł=Broccoli; kalafior=Cauliflower; bakłażan=Eggplant; cukinia=Zucchini;
        karczoch=Artichoke; szparagi=Asparagus; rzodkiewka=Radish; burak=Beetroot; brukselka=Brussels sprout; por=Leek; kalarepa=Kohlrabi;
          okra=Okra; pasternak=Parsnip; batat=Sweet potato; romanesco=Romanesco broccoli""",
    "Polskie potrawy": """
        pierogi=Pierogi; bigos=Bigos; żurek=Sour cereal soup; barszcz czerwony=Borscht; gołąbki=Gołąbki; kotlet schabowy=Kotlet schabowy;
        placki ziemniaczane=Potato pancake; rosół=Rosół; flaki=Flaki; oscypek=Oscypek; kaszanka=Kaszanka; kiełbasa=Kielbasa;
        pączek=Pączki; faworki=Angel wings; sernik=Sernik; makowiec=Poppy seed roll; rogal świętomarciński=St. Martin's croissant;
        zapiekanka=Zapiekanka; knedle=Knödel; kopytka=Kopytka; kluski śląskie=Silesian dumplings; mizeria=Mizeria; ogórki kiszone=Pickled cucumber;
        kapusta kiszona=Sauerkraut; smalec=Lard; golonka=Ham hock; obwarzanek krakowski=Obwarzanek krakowski; piernik toruński=Toruń gingerbread;
        chłodnik=Chłodnik; tatar=Steak tartare; zupa ogórkowa=Cucumber soup; krówka=Krówki; sękacz=Šakotis; śledź=Soused herring""",
    "Ciasta i desery": """
        tiramisu=Tiramisu; panna cotta=Panna cotta; creme brulee=Crème brûlée; makaroniki=Macaron; eklerka=Éclair; brownie=Chocolate brownie;
        beza Pavlova=Pavlova (dessert); szarlotka=Apple pie; strudel jabłkowy=Apple strudel; donut=Doughnut; gofry=Waffle; naleśniki=Crêpe;
        lody=Ice cream; churros=Churro; baklava=Baklava; muffin=Muffin; babeczka cupcake=Cupcake; croissant=Croissant; profiterole=Profiterole;
        cannoli=Cannoli; tort szwarcwaldzki=Black Forest gateau; tort Sachera=Sachertorte; galaretka=Gelatin dessert; 
        mochi=Mochi; pianki marshmallow=Marshmallow; wata cukrowa=Cotton candy; sernik=Cheesecake; ciasto marchewkowe=Carrot cake;
        rolada=Swiss roll; panettone=Panettone;  chałwa=Halva; suflet=Soufflé""",
    "Zabytki świata": """
        Wieża Eiffla=Eiffel Tower; Koloseum=Colosseum; Big Ben=Big Ben; Statua Wolności=Statue of Liberty; Tadź Mahal=Taj Mahal;
        Wielki Mur Chiński=Great Wall of China; Machu Picchu=Machu Picchu; Petra=Petra; Chrystus Odkupiciel=Christ the Redeemer (statue);
        Krzywa Wieża w Pizie=Leaning Tower of Pisa; Sagrada Familia=Sagrada Família; Opera w Sydney=Sydney Opera House; Stonehenge=Stonehenge;
        piramidy w Gizie=Giza pyramid complex; Akropol=Acropolis of Athens; Brama Brandenburska=Brandenburg Gate; Łuk Triumfalny=Arc de Triomphe;
        Hagia Sophia=Hagia Sophia; Angkor Wat=Angkor Wat; Mount Rushmore=Mount Rushmore; most Golden Gate=Golden Gate Bridge; Burdż Chalifa=Burj Khalifa;
        sobór Wasyla Błogosławionego=Saint Basil's Cathedral; zamek Neuschwanstein=Neuschwanstein Castle; Tower Bridge=Tower Bridge;
        posągi moai=Moai; Chichén Itzá=El Castillo, Chichen Itza; Alhambra=Alhambra; Notre-Dame=Notre-Dame de Paris; Luwr=Louvre Pyramid;
        fontanna di Trevi=Trevi Fountain; Biały Dom=White House; Atomium=Atomium; Empire State Building=Empire State Building""",
    "Dyscypliny sportowe": """
        curling=Curling; szermierka=Fencing; łucznictwo=Archery; siatkówka=Volleyball; koszykówka=Basketball; piłka ręczna=Handball; rugby=Rugby union;
        baseball=Baseball; krykiet=Cricket; hokej na lodzie=Ice hockey; hokej na trawie=Field hockey; tenis=Tennis; tenis stołowy=Table tennis; badminton=Badminton;
        squash=Squash (sport); golf=Golf; biathlon=Biathlon; skoki narciarskie=Ski jumping; bobsleje=Bobsleigh; skeleton=Skeleton (sport);
        saneczkarstwo=Luge; łyżwiarstwo figurowe=Figure skating; skok o tyczce=Pole vault; rzut młotem=Hammer throw; pchnięcie kulą=Shot put;
        rzut oszczepem=Javelin throw; bieg przez płotki=Hurdling; judo=Judo; sumo=Sumo; zapasy=Wrestling; boks=Boxing; żużel=Motorcycle speedway;
        windsurfing=Windsurfing; wioślarstwo=Rowing (sport); piłka wodna=Water polo; polo=Polo; snooker=Snooker; kręgle=Bowling;
        podnoszenie ciężarów=Olympic weightlifting; wspinaczka sportowa=Sport climbing; """,
    "Samochody": """
        Fiat 126p maluch=Fiat 126; Polonez=FSO Polonez; Syrena=FSO Syrena; Trabant=Trabant 601; Volkswagen Garbus=Volkswagen Beetle; Mini=Mini;
        Fiat 500=Fiat 500; Citroën 2CV=Citroën 2CV; Ford Mustang=Ford Mustang (first generation); Porsche 911=Porsche 911; DeLorean=DMC DeLorean;
        Tesla Model S=Tesla Model S; Tesla Cybertruck=Tesla Cybertruck; Fiat Multipla=Fiat Multipla; Smart=Smart Fortwo; Hummer H2=Hummer H2;
        Mercedes klasy G=Mercedes-Benz G-Class; Ferrari F40=Ferrari F40; Lamborghini Countach=Lamborghini Countach; Bugatti Veyron=Bugatti Veyron;
        Jeep Wrangler=Jeep Wrangler; Toyota Prius=Toyota Prius; Volkswagen ogórek=Volkswagen Type 2; Łada Niva=Lada Niva;
        Chevrolet Corvette=Chevrolet Corvette; Jaguar E-Type=Jaguar E-Type; Rolls-Royce Phantom=Rolls-Royce Phantom VII; Volkswagen Golf=Volkswagen Golf;
        BMW i8=BMW i8; Nissan GT-R=Nissan GT-R; Dodge Viper=Dodge Viper; Škoda Octavia=Škoda Octavia; Renault Twizy=Renault Twizy; Fiat Panda=Fiat Panda""",
    "Narzędzia": """
        młotek=Hammer; śrubokręt=Screwdriver; piła ręczna=Hand saw; siekiera=Axe; kombinerki=Lineman's pliers; klucz francuski=Adjustable spanner;
        klucz imbusowy=Hex key; wiertarka=Drill; poziomica=Spirit level; suwmiarka=Calipers; imadło=Vise; dłuto=Chisel; strug hebel=Plane (tool); pilnik=File (tool);
        łom=Crowbar (tool); łopata=Shovel; grabie=Rake (tool); widły=Pitchfork; kosa=Scythe; sierp=Sickle; taczka=Wheelbarrow; sekator=Pruning shears;
        piła łańcuchowa=Chainsaw; szlifierka kątowa=Angle grinder; lutownica=Soldering iron; miara zwijana=Tape measure; kielnia=Trowel;
        kilof=Pickaxe; konewka=Watering can; ścisk stolarski=C-clamp; wyrzynarka=Jigsaw (tool); kowadło=Anvil; spawarka=Arc welding;
        młot pneumatyczny=Jackhammer; betoniarka=Concrete mixer;  motyka=Hoe (tool); wałek malarski=Paint roller; drabina=Ladder""",
    "Grzyby": """
        borowik szlachetny prawdziwek=Boletus edulis; muchomor czerwony=Amanita muscaria; muchomor sromotnikowy=Amanita phalloides; kurka=Cantharellus cibarius;
        podgrzybek=Imleria badia; maślak=Suillus luteus; mleczaj rydz=Lactarius deliciosus; czubajka kania=Macrolepiota procera; pieczarka=Agaricus bisporus;
        boczniak=Pleurotus ostreatus; smardz=Morchella esculenta;  koźlarz czerwony=Leccinum aurantiacum;
        opieńka miodowa=Armillaria mellea; purchawka=Lycoperdon perlatum; purchawica olbrzymia=Calvatia gigantea; sromotnik smrodliwy=Phallus impudicus;
        shiitake=Shiitake; enoki=Flammulina filiformis; huba=Fomes fomentarius; trufla=Tuber melanosporum; żółciak siarkowy=Laetiporus sulphureus;
        borowik szatański=Rubroboletus satanas; czernidłak kołpakowaty=Coprinus comatus; soplówka jeżowata=Hericium erinaceus; uszak bzowy=Auricularia auricula-judae;
        szmaciak gałęzisty=Sparassis crispa; gwiazdosz=Geastrum triplex; piestrzenica kasztanowata=Gyromitra esculenta; goryczak żółciowy=Tylopilus felleus""",
    "Słynne obrazy": """
        Mona Lisa=Mona Lisa; Gwiaździsta noc=The Starry Night; Krzyk=The Scream; Dama z gronostajem=Lady with an Ermine; Dziewczyna z perłą=Girl with a Pearl Earring;
        Ostatnia Wieczerza=The Last Supper (Leonardo); Narodziny Wenus=The Birth of Venus; Stworzenie Adama=The Creation of Adam; Straż nocna=The Night Watch;
        Bitwa pod Grunwaldem=Battle of Grunwald (painting); Stańczyk=Stańczyk (painting); Pocałunek=The Kiss (Klimt); Wielka fala w Kanagawie=The Great Wave off Kanagawa;
        Słoneczniki=Sunflowers (Van Gogh series); Szkoła ateńska=The School of Athens; Las Meninas=Las Meninas; Wolność wiodąca lud na barykady=Liberty Leading the People;
        Wędrowiec nad morzem mgły=Wanderer above the Sea of Fog; American Gothic=American Gothic; Impresja wschód słońca=Impression, Sunrise;
        Szał uniesień=Frenzy of Exultations; Ogród rozkoszy ziemskich=The Garden of Earthly Delights; Portret Arnolfinich=Arnolfini Portrait;
        Mleczarka=The Milkmaid (Vermeer); Wieża Babel=The Tower of Babel (Bruegel); Napoleon przekraczający Alpy=Napoleon Crossing the Alps;
        Babie lato=Indian Summer (painting); Hołd pruski=Prussian Homage (painting); Śniadanie na trawie=Le Déjeuner sur l'herbe;
        Taras kawiarni w nocy=Café Terrace at Night; Jedzący kartofle=The Potato Eaters; Czarny kwadrat=Black Square (painting);
        Niedzielne popołudnie na wyspie Grande Jatte=A Sunday Afternoon on the Island of La Grande Jatte; Bal w Moulin de la Galette=Bal du moulin de la Galette;
        Myśliwi na śniegu=The Hunters in the Snow; """,
    "Sportowcy": """
        Robert Lewandowski=Robert Lewandowski; Iga Świątek=Iga Świątek; Adam Małysz=Adam Małysz; Kamil Stoch=Kamil Stoch; Robert Kubica=Robert Kubica;
        Justyna Kowalczyk=Justyna Kowalczyk; Agnieszka Radwańska=Agnieszka Radwańska; Anita Włodarczyk=Anita Włodarczyk; Mariusz Pudzianowski=Mariusz Pudzianowski;
        Marcin Gortat=Marcin Gortat; Zbigniew Boniek=Zbigniew Boniek; Wojciech Szczęsny=Wojciech Szczęsny; Bartosz Zmarzlik=Bartosz Zmarzlik; Otylia Jędrzejczak=Otylia Jędrzejczak;
        Jan Błachowicz=Jan Błachowicz; Joanna Jędrzejczyk=Joanna Jędrzejczyk; Hubert Hurkacz=Hubert Hurkacz; Piotr Żyła=Piotr Żyła; Lionel Messi=Lionel Messi;
        Cristiano Ronaldo=Cristiano Ronaldo; Usain Bolt=Usain Bolt; Michael Phelps=Michael Phelps; Serena Williams=Serena Williams; Roger Federer=Roger Federer;
        Rafael Nadal=Rafael Nadal; Novak Djokovic=Novak Djokovic; Michael Jordan=Michael Jordan; LeBron James=LeBron James; Mike Tyson=Mike Tyson; Muhammad Ali=Muhammad Ali;
        Lewis Hamilton=Lewis Hamilton; Michael Schumacher=Michael Schumacher; Tiger Woods=Tiger Woods; David Beckham=David Beckham; 
        Diego Maradona=Diego Maradona; Kylian Mbappé=Kylian Mbappé; Simone Biles=Simone Biles; Shaquille O'Neal=Shaquille O'Neal""",
    "Zwierzęta świata": """
        surykatka=Meerkat; kapibara=Capybara; pancernik=Armadillo; mrówkojad=Giant anteater; leniwiec=Sloth; lemur katta=Ring-tailed lemur; dziobak=Platypus; kolczatka=Echidna;
        koala=Koala; wombat=Wombat; diabeł tasmański=Tasmanian devil; tapir=Tapir; okapi=Okapi; hipopotam=Hippopotamus; nosorożec=Rhinoceros; guziec=Common warthog;
        hiena=Spotted hyena; gepard=Cheetah; ryś=Lynx; rosomak=Wolverine; borsuk=European badger; wydra=Otter; bóbr=Beaver; panda wielka=Giant panda; panda czerwona=Red panda;
        orangutan=Orangutan; mandryl=Mandrill; fenek=Fennec fox; alpaka=Alpaca; żubr=European bison; mors=Walrus; narwal=Narwhal; manat=Manatee; axolotl=Axolotl;
        waran z Komodo=Komodo dragon; kameleon=Chameleon; pangolin łuskowiec=Pangolin; jeżozwierz=Porcupine; szop pracz=Raccoon; skunks=Skunk""",
    "Postacie historyczne": """
        Józef Piłsudski=Józef Piłsudski; Mikołaj Kopernik=Nicolaus Copernicus; Maria Skłodowska-Curie=Marie Curie; Fryderyk Chopin=Frédéric Chopin;
        Tadeusz Kościuszko=Tadeusz Kościuszko; Jan III Sobieski=John III Sobieski; Adam Mickiewicz=Adam Mickiewicz; Henryk Sienkiewicz=Henryk Sienkiewicz;
        Lech Wałęsa=Lech Wałęsa; Napoleon Bonaparte=Napoleon; Albert Einstein=Albert Einstein; Isaac Newton=Isaac Newton; Winston Churchill=Winston Churchill;
        Abraham Lincoln=Abraham Lincoln; George Washington=George Washington; Mahatma Gandhi=Mahatma Gandhi; Karol Marks=Karl Marx; Karol Darwin=Charles Darwin;
        Nikola Tesla=Nikola Tesla; Wolfgang Amadeusz Mozart=Wolfgang Amadeus Mozart; Ludwig van Beethoven=Ludwig van Beethoven; William Szekspir=William Shakespeare;
        Juliusz Cezar=Julius Caesar; Henryk VIII=Henry VIII; Elżbieta I=Elizabeth I; Ludwik XIV=Louis XIV; Katarzyna Wielka=Catherine the Great;
        Krzysztof Kolumb=Christopher Columbus; Galileusz=Galileo Galilei; Che Guevara=Che Guevara; Jurij Gagarin=Yuri Gagarin; Neil Armstrong=Neil Armstrong;
        Zygmunt Freud=Sigmund Freud; Martin Luther King=Martin Luther King Jr.; Nefertiti=Nefertiti Bust; Józef Stalin=Joseph Stalin; Lenin=Vladimir Lenin""",
    "Kwiaty i rośliny": """
        słonecznik=Common sunflower; tulipan=Tulip; róża=Rose; konwalia=Lily of the valley; stokrotka=Bellis perennis; mak=Papaver rhoeas; chaber=Centaurea cyanus;
        mniszek lekarski=Taraxacum officinale; krokus=Crocus; przebiśnieg=Galanthus nivalis; żonkil narcyz=Narcissus (plant); hiacynt=Hyacinth (plant); lawenda=Lavandula;
        piwonia=Peony; hortensja=Hydrangea; storczyk=Phalaenopsis; bratek=Pansy; irys=Iris (plant); niezapominajka=Myosotis; lilia wodna=Nymphaea alba;
        magnolia=Magnolia; bez lilak=Syringa vulgaris; goździk=Dianthus caryophyllus; dalia=Dahlia; kaktus=Cactus; aloes=Aloe vera; paproć=Fern;
        muchołówka=Venus flytrap; bluszcz=Hedera helix; pokrzywa=Urtica dioica; koniczyna=Trifolium repens; oset=Carduus; jemioła=Viscum album; monstera=Monstera deliciosa;
        gwiazda betlejemska poinsecja=Poinsettia; ostrokrzew=Ilex aquifolium; wrzos=Calluna""",
    "Części samochodowe": """
        deska rozdzielcza=Dashboard; drzwi=Car door; felga=Alloy wheel; fotel=Car seat; hamulec ręczny=Parking brake; kable rozruchowe=Jumper cable; kierownica=Steering wheel;
        kierunkowskaz=Automotive lighting; klocki hamulcowe=Brake pad; kołpak=Hubcap; lusterko boczne=Wing mirror; lusterko wsteczne=Rear-view mirror; maska=Hood (car);
        pas bezpieczeństwa=Seat belt; pasek rozrządu=Timing belt (camshaft); prędkościomierz=Speedometer; silnik=Internal combustion engine; skrzynia biegów=Manual transmission;
        tempomat=Cruise control; wentylator chłodnicy=Fan (machine); wycieraczki=Windscreen wiper; zagłówek=Head restraint; zawieszenie (amortyzator, sprężyna)=Coilover;
        zderzak=Bumper (car); """,
    "Instrumenty muzyczne": """
        akordeon=Accordion; banjo=Banjo; cymbałki=Glockenspiel; djembe=Djembe; fagot=Bassoon; flażolet (tin whistle)=Tin whistle; flet poprzeczny=Western concert flute;
        fletnia Pana=Pan flute; fortepian=Grand piano; gitara elektryczna=Electric guitar; gitara klasyczna=Classical guitar; harfa=Harp; harmonijka ustna=Harmonica; kalimba=Mbira;
        kastaniety=Castanets; kontrabas=Double bass; lira=Lyre; mandolina=Mandolin; marakasy=Maraca; obój=Oboe; organy=Pipe organ; pianino=Upright piano; puzon=Trombone;
        saksofon=Saxophone; skrzypce=Violin; talerze=Clash cymbals; tamburyn=Tambourine; trójkąt=Triangle (musical instrument); trąbka=Trumpet; tuba=Tuba; ukulele=Ukulele;
        werbel=Snare drum; wiolonczela=Cello""",
    "Sprzęty i gadżety kuchenne": """
        aeropress=AeroPress; blacha do pieczenia=Sheet pan; chlebak=Breadbox; chochla=Ladle (spoon); durszlak=Colander; foremka do lodu=Ice cube tray; kawiarka=Moka pot; keksówka=Loaf pan;
        kieliszki do jajek=Egg cup; maselniczka=Butter dish; miarka kuchenna=Measuring cup; moździerz=Mortar and pestle; młynek ręczny=Coffee grinder;
        obieraczka=Peeler; opiekacz do kanapek=Pie iron; ostrzałka do noży=Knife sharpening; otwieracz do konserw=Can opener;
 pałeczki=Chopsticks; prasa do tortilli=Tortilla press; praska do ziemniaków=Potato ricer; rondel=Saucepan;
        rękaw cukierniczy=Pastry bag; termometr kuchenny=Meat thermometer; tortownica=Springform pan; trzepaczka spiralna=Whisk; tłuczek do mięsa=Meat tenderizer; wok=Wok;
        zaparzacz do herbaty=Infuser; łyżka cedzakowa=Slotted spoon""",
    "Ptaszory": """
        ara (papuga)=Scarlet macaw; bielik amerykański=Bald eagle; bocian biały=White stork; czapla=Grey heron; dzięcioł duży=Great spotted woodpecker; flaming=American flamingo;
        gil=Eurasian bullfinch; gołąb=Rock dove; gęś gęgawa=Greylag goose; kaczka krzyżówka=Mallard; kanarek=Domestic canary; koliber=Hummingbird; kormoran=Great cormorant;
        kos=Common blackbird; kruk=Common raven; mewa=European herring gull; myszołów=Common buzzard; paw=Indian peafowl; perkoz dwuczuby=Great crested grebe; sikora bogatka=Great tit;
        sokół wędrowny=Peregrine falcon; sroka=Eurasian magpie; sójka=Eurasian jay; tukan=Toco toucan; wrona siwa=Hooded crow; wróbel=House sparrow; łabędź niemy=Mute swan; żuraw=Common crane""",
    "Sery": """
        Rycki Edam=Edam cheese; brie=Brie; burrata=Burrata; caciocavallo (scamorza)=Caciocavallo; camembert=Camembert; cheddar=Cheddar cheese; feta=Feta; gorgonzola=Gorgonzola;
        gouda=Gouda cheese; halloumi=Halloumi; mascarpone (serek śmietankowy)=Mascarpone; mozzarella=Mozzarella; oscypek=Oscypek; parmezan=Parmesan; ricotta=Ricotta; ser kozi=Goat cheese;
        ser smażony=Smažený sýr; ser z niebieską pleśnią (rokpol)=Blue cheese; serek wiejski=Cottage cheese; stracciatella=Stracciatella di bufala; ementaler=Emmental cheese;
        pecorino=Pecorino romano; tylżycki=Tilsit cheese""",
    "Miejsca w Poznaniu": """
        Biblioteka Raczyńskich=pl:Biblioteka Raczyńskich w Poznaniu; Brama Poznania=pl:Brama Poznania ICHOT; Collegium Minus (Aula UAM)=pl:Collegium Minus w Poznaniu; Cytadela=pl:Park Cytadela w Poznaniu;
        Dworzec Główny=pl:Poznań Główny; Jezioro Maltańskie=pl:Jezioro Maltańskie; Okrąglak=pl:Okrąglak w Poznaniu; Stary Browar=pl:Stary Browar; Stary Rynek i ratusz=pl:Ratusz w Poznaniu;
        Teatr Wielki=pl:Teatr Wielki im. Stanisława Moniuszki w Poznaniu; Warta=pl:Warta; Zamek Cesarski=pl:Zamek Cesarski w Poznaniu; fara=pl:Bazylika Matki Bożej Nieustającej Pomocy, św. Marii Magdaleny i św. Stanisława Biskupa w Poznaniu;
        kampus Morasko=pl:Kampus Morasko; katedra=pl:Bazylika archikatedralna Świętych Apostołów Piotra i Pawła w Poznaniu; most Jordana=pl:Most Biskupa Jordana w Poznaniu; most św. Rocha=pl:Most św. Rocha w Poznaniu;
        mural na Śródce=pl:Opowieść śródecka z trębaczem na dachu i kotem w tle; park Sołacki=pl:Park Sołacki w Poznaniu; park Wilsona=pl:Park Wilsona w Poznaniu;
        plac Mickiewicza (Poznańskie Krzyże)=pl:Pomnik Ofiar Czerwca 1956 w Poznaniu; plac Wolności=pl:Plac Wolności w Poznaniu; rondo Kaponiera=pl:Rondo Kaponiera w Poznaniu; stadion Lecha=pl:Stadion Poznań;
        wieża RTV Piątkowo=pl:RTCN Poznań (Piątkowo); Palmiarnia=pl:Palmiarnia Poznańska; Strzeszynek=pl:Jezioro Strzeszyńskie; plac Kolegiacki=pl:Plac Kolegiacki w Poznaniu;
        Termy Maltańskie=pl:Termy Maltańskie; Dworzec Letni=pl:Dworzec Letni w Poznaniu; ulica Święty Marcin=pl:Ulica Święty Marcin w Poznaniu; ulica Półwiejska=pl:Ulica Półwiejska w Poznaniu;
        Targi Poznańskie=pl:Międzynarodowe Targi Poznańskie; hala Arena=pl:Hala Arena w Poznaniu; Zamek Przemysła=pl:Zamek Królewski w Poznaniu; Stare Zoo=pl:Stare Zoo w Poznaniu;
        Stary Marych=pl:Pomnik Starego Marycha w Poznaniu; Bamberka=pl:Studzienka Bamberki w Poznaniu""",
    "W jakim to województwie": """
        dolnośląskie (Wrocław)=Wrocław; dolnośląskie (Śnieżka)=Sněžka; kujawsko-pomorskie (Kruszwica)=Kruszwica; kujawsko-pomorskie (Toruń)=Toruń; lubelskie (Kazimierz Dolny)=Kazimierz Dolny;
        lubelskie (Lublin)=Lublin Castle; lubuskie (winnice)=pl:Zielona Góra; lubuskie (Świebodzin)=Christ the King Statue, Świebodzin; mazowieckie (Suntago)=pl:Suntago; mazowieckie (Warszawa)=Warsaw;
        małopolskie (Maczuga Herkulesa)=pl:Maczuga Herkulesa; małopolskie (Morskie Oko)=Morskie Oko; małopolskie (Zakopane)=Zakopane; opolskie (Opole)=Opole; podkarpackie (Bieszczady)=Bieszczady National Park;
        podkarpackie (Solina)=Solina Dam; podlaskie (Białowieża)=Białowieża Forest; pomorskie (Hel)=Hel Peninsula; pomorskie (Malbork)=Malbork Castle; pomorskie (Łeba, wydmy)=Słowiński National Park;
        warmińsko-mazurskie (Mazury)=Masurian Lake District; warmińsko-mazurskie (Mikołajki)=Mikołajki; wielkopolskie (Lednica)=pl:Brama Ryba; zachodniopomorskie (Kołobrzeg)=Kołobrzeg; zachodniopomorskie (Wolin)=Wolin National Park;
        łódzkie (Łódź, Piotrkowska)=Piotrkowska Street; śląskie (Jasna Góra)=Jasna Góra Monastery; śląskie (Katowice)=Spodek; świętokrzyskie (Krzyżtopór)=Krzyżtopór; świętokrzyskie (Łysica)=pl:Łysica;
        podlaskie (Białystok, Pałac Branickich)=Branicki Palace, Białystok""",
    "Wydarzenia": """
        Black Lives Matter=Black Lives Matter; Eurowizja=Eurovision Song Contest 2023; Okrągły Stół=pl:Okrągły Stół (Polska); Pol'and'Rock (Woodstock)=Pol'and'Rock Festival; Strajk Kobiet=October 2020 Polish protests;
        bitwa pod Grunwaldem=Battle of Grunwald; bomba atomowa (Hiroszima)=Atomic bombings of Hiroshima and Nagasaki; chrzest Polski=Christianization of Poland; katastrofa smoleńska=Smolensk air disaster;
        lądowanie na Księżycu=Apollo 11; pandemia COVID-19=COVID-19 pandemic; parada równości=Equality Parade (Warsaw); pogrzeb papieża=Funeral of Pope John Paul II; pożary w Australii=2019–20 Australian bushfire season;
        rewolucja francuska=Storming of the Bastille; stan wojenny=Martial law in Poland; upadek muru berlińskiego=Fall of the Berlin Wall; wręczenie Nagrody Nobla=Nobel Prize;
        zabójstwo Juliusza Cezara=Assassination of Julius Caesar; zagłada Pompejów=The Last Day of Pompeii; zamach na Kennedy'ego=Assassination of John F. Kennedy;
        zamach na World Trade Center=September 11 attacks; zaprzysiężenie prezydenta=pl:Zaprzysiężenie Prezydenta Rzeczypospolitej Polskiej; powstanie warszawskie=Warsaw Uprising; lądowanie w Normandii=Normandy landings; Euro 2012=UEFA Euro 2012""",
    "Politycy": """
        Donald Tusk=pl:Donald Tusk; Jarosław Kaczyński=pl:Jarosław Kaczyński; Andrzej Duda=pl:Andrzej Duda; Karol Nawrocki=pl:Karol Nawrocki; Rafał Trzaskowski=pl:Rafał Trzaskowski; Mateusz Morawiecki=pl:Mateusz Morawiecki;
        Szymon Hołownia=pl:Szymon Hołownia; Władysław Kosiniak-Kamysz=pl:Władysław Kosiniak-Kamysz; Sławomir Mentzen=pl:Sławomir Mentzen; Krzysztof Bosak=pl:Krzysztof Bosak; Grzegorz Braun=pl:Grzegorz Braun;
        Janusz Korwin-Mikke=pl:Janusz Korwin-Mikke; Radosław Sikorski=pl:Radosław Sikorski; Zbigniew Ziobro=pl:Zbigniew Ziobro; Beata Szydło=pl:Beata Szydło; Aleksander Kwaśniewski=pl:Aleksander Kwaśniewski;
        Bronisław Komorowski=pl:Bronisław Komorowski; Włodzimierz Czarzasty=pl:Włodzimierz Czarzasty; Robert Biedroń=pl:Robert Biedroń; Adrian Zandberg=pl:Adrian Zandberg; Magdalena Biejat=pl:Magdalena Biejat;
        Antoni Macierewicz=pl:Antoni Macierewicz; Donald Trump=pl:Donald Trump; Joe Biden=pl:Joe Biden; Barack Obama=pl:Barack Obama; Władimir Putin=pl:Władimir Putin; Wołodymyr Zełenski=pl:Wołodymyr Zełenski;
        Emmanuel Macron=pl:Emmanuel Macron; Angela Merkel=pl:Angela Merkel; Viktor Orbán=pl:Viktor Orbán; Giorgia Meloni=pl:Giorgia Meloni; Kim Dzong Un=pl:Kim Dzong Un; Xi Jinping=pl:Xi Jinping;
        Ursula von der Leyen=pl:Ursula von der Leyen""",
    "Polscy artyści muzyczni": """
        Dawid Podsiadło=pl:Dawid Podsiadło; sanah=pl:sanah; Doda=pl:Doda (piosenkarka); Edyta Górniak=pl:Edyta Górniak; Margaret=pl:Margaret (piosenkarka);
        Sylwia Grzeszczak=pl:Sylwia Grzeszczak; Ewa Farna=pl:Ewa Farna; Kayah=pl:Kayah; Roksana Węgiel=pl:Roksana Węgiel; Viki Gabor=pl:Viki Gabor;
        Michał Szpak=pl:Michał Szpak; Justyna Steczkowska=pl:Justyna Steczkowska; Maryla Rodowicz=pl:Maryla Rodowicz; Czesław Niemen=pl:Czesław Niemen; Krzysztof Krawczyk=pl:Krzysztof Krawczyk;
        Zbigniew Wodecki=pl:Zbigniew Wodecki; Anna Jantar=pl:Anna Jantar; Violetta Villas=pl:Violetta Villas; Irena Santor=pl:Irena Santor; Marek Grechuta=pl:Marek Grechuta;
        Ryszard Rynkowski=pl:Ryszard Rynkowski; Andrzej Piaseczny=pl:Andrzej Piaseczny; Beata Kozidrak=pl:Beata Kozidrak; Urszula=pl:Urszula (piosenkarka); Ryszard Riedel=pl:Ryszard Riedel;
        Grzegorz Ciechowski=pl:Grzegorz Ciechowski; Kora=pl:Kora Jackowska; Kazik Staszewski=pl:Kazik Staszewski; Muniek Staszczyk=pl:Zygmunt Staszczyk; Artur Rojek=pl:Artur Rojek;
        Katarzyna Nosowska=pl:Katarzyna Nosowska; Brodka=pl:Monika Brodka; Zenon Martyniuk=pl:Zenon Martyniuk; Sławomir=pl:Sławomir Zapała; 
        Taco Hemingway=pl:Taco Hemingway; Quebonafide=pl:Quebonafide; Mata=pl:Mata (raper); O.S.T.R.=pl:O.S.T.R.; Peja=pl:Peja (raper)""",
    "Owady i robaki": """
        biedronka=Coccinella septempunctata; pszczoła=Western honey bee; osa=Vespula germanica; szerszeń=European hornet; trzmiel=Bombus terrestris;
        mrówka=Ant; mucha=Housefly; komar=Mosquito; ważka=Dragonfly; motyl paź królowej=Papilio machaon;
        ćma=Moth; gąsienica=Caterpillar; modliszka=European mantis; patyczak=Phasmatodea; konik polny=Grasshopper;
        świerszcz=Gryllus campestris; karaluch=Cockroach; stonka ziemniaczana=Colorado potato beetle; jelonek rogacz=Lucanus cervus; żuk gnojarz=Dung beetle;
        świetlik=Lampyris noctiluca; skorek=Forficula auricularia; pluskwa=Bed bug; kleszcz=Ixodes ricinus; pająk krzyżak=Araneus diadematus;
        tarantula=Tarantula; skorpion=Scorpion; stonoga=Woodlouse; dżdżownica=Lumbricus terrestris; pijawka=Hirudo medicinalis""",
    "Ryby i morskie stworzenia": """
        rekin młot=Hammerhead shark; żarłacz biały=Great white shark; płaszczka=Stingray; rozdymka=Tetraodontidae; błazenek=Amphiprion ocellaris;
        konik morski=Seahorse; węgorz=European eel; murena=Moray eel; karp=Common carp; szczupak=Northern pike;
        sum=Wels catfish; łosoś=Atlantic salmon; tuńczyk=Atlantic bluefin tuna; śledź=Atlantic herring; flądra=European flounder;
        miecznik=Swordfish; pirania=Red-bellied piranha; żabnica=Lophius piscatorius; ośmiornica=Octopus; kałamarnica=Squid;
        meduza=Jellyfish; rozgwiazda=Starfish; jeżowiec=Sea urchin; krab=Crab; homar=Homarus gammarus;
        krewetka=Shrimp; małża=Blue mussel; ukwiał=Sea anemone; koralowiec=Coral; delfin=Common bottlenose dolphin;
        orka=Orca; płetwal błękitny=Blue whale""",
    "Zawody": """
        strażak=Firefighter; policjant=Police officer; lekarz=Physician; dentysta=Dentist; pielęgniarka=Nursing;
        weterynarz=Veterinarian; kucharz=Chef; piekarz=Baker; kelner=Waiting staff; barman=Bartender;
        fryzjer=Hairdresser; krawiec=Tailor; szewc=Shoemaking; stolarz=Carpentry; murarz=Bricklayer;
        spawacz=Welder; hydraulik=Plumber; elektryk=Electrician; mechanik=Auto mechanic; górnik=Miner;
        rolnik=Farmer; pszczelarz=Beekeeper; rybak=Fisherman; kominiarz=Chimney sweep; listonosz=Mail carrier;
        pilot=Aircraft pilot; sędzia=Judge; nauczyciel=Teacher; fotograf=Photographer; kowal=Blacksmith""",
    "Kosmos": """
        Słońce=Sun; Księżyc=Moon; Merkury=Mercury (planet); Wenus=Venus; Ziemia=Earth;
        Mars=Mars; Jowisz=Jupiter; Saturn=Saturn; Uran=Uranus; Neptun=Neptune;
        Pluton=Pluto; Droga Mleczna=Milky Way; galaktyka Andromedy=Andromeda Galaxy; mgławica Orzeł (Filary Stworzenia)=Pillars of Creation; mgławica Krab=Crab Nebula;
        czarna dziura=Black hole; kometa=Comet; planetoida=Asteroid; meteoryt=Meteorite; zaćmienie Słońca=Solar eclipse;
        zorza polarna=Aurora; ; Międzynarodowa Stacja Kosmiczna=International Space Station; teleskop Hubble'a=Hubble Space Telescope;
        teleskop Webba=James Webb Space Telescope; wahadłowiec=Space Shuttle; łazik marsjański=Curiosity (rover); Sputnik=Sputnik 1; skafander kosmiczny=Extravehicular Mobility Unit""",
    "Przyprawy i zioła": """
        cynamon=Cinnamon; wanilia=Vanilla; kurkuma=Turmeric; imbir=Ginger; goździki=Clove;
        gałka muszkatołowa=Nutmeg; kardamon=Cardamom; anyż gwiazdkowy=Illicium verum; szafran=Saffron; papryka=Paprika;
        chili=Chili pepper; pieprz=Black pepper; sól=Salt; ziele angielskie=Allspice; liść laurowy=Bay leaf;
        kminek=Caraway; kumin=Cumin; kolendra=Coriander; gorczyca=Mustard seed; czosnek=Garlic;
        bazylia=Basil; oregano=Oregano; tymianek=Thyme; rozmaryn=Rosemary; szałwia=Salvia officinalis;
        mięta=Mentha spicata; koperek=Dill; pietruszka=Parsley; szczypiorek=Chives; majeranek=Marjoram""",
    "Aktorzy": """
        Tom Hanks=Tom Hanks; Leonardo DiCaprio=Leonardo DiCaprio; Brad Pitt=Brad Pitt; Johnny Depp=Johnny Depp; Keanu Reeves=Keanu Reeves;
        Morgan Freeman=Morgan Freeman; Will Smith=Will Smith; Tom Cruise=Tom Cruise; Robert De Niro=Robert De Niro; Al Pacino=Al Pacino;
        Arnold Schwarzenegger=Arnold Schwarzenegger; Sylvester Stallone=Sylvester Stallone; Jackie Chan=Jackie Chan; Dwayne Johnson=Dwayne Johnson; Meryl Streep=Meryl Streep;
        Julia Roberts=Julia Roberts; Angelina Jolie=Angelina Jolie; Scarlett Johansson=Scarlett Johansson; Margot Robbie=Margot Robbie; Emma Watson=Emma Watson;
        Cezary Pazura=pl:Cezary Pazura; Bogusław Linda=pl:Bogusław Linda; Janusz Gajos=pl:Janusz Gajos; Marek Kondrat=pl:Marek Kondrat; Jerzy Stuhr=pl:Jerzy Stuhr;
        Maciej Stuhr=pl:Maciej Stuhr; Borys Szyc=pl:Borys Szyc; Tomasz Karolak=pl:Tomasz Karolak; Tomasz Kot=pl:Tomasz Kot; Piotr Adamczyk=pl:Piotr Adamczyk (aktor);
        Robert Więckiewicz=pl:Robert Więckiewicz; Andrzej Grabowski=pl:Andrzej Grabowski (aktor); Krystyna Janda=pl:Krystyna Janda; Małgorzata Kożuchowska=pl:Małgorzata Kożuchowska; Joanna Kulig=pl:Joanna Kulig;
        Agnieszka Dygant=pl:Agnieszka Dygant""",
    "Zabawki i gry": """
        klocki LEGO=Lego; kostka Rubika=Rubik's Cube; pluszowy miś=Teddy bear; lalka Barbie=Barbie; jojo=Yo-yo; bączek=Spinning top; puzzle=Jigsaw puzzle;
        szachy=Chess; warcaby=Draughts; domino=Dominoes; Monopoly=Monopoly (game); Scrabble=Scrabble; Jenga=Jenga; chińczyk=Mensch ärgere Dich nicht;
        karty do gry=Playing card; kości do gry=Dice; hulajnoga=Kick scooter; hula-hoop=Hula hoop; skakanka=Skipping rope; latawiec=Kite;
        frisbee=Frisbee; fidget spinner=Fidget spinner; koń na biegunach=Rocking horse; domek dla lalek=Dollhouse; matrioszka=Matryoshka doll; Tamagotchi=Tamagotchi;
        Furby=Furby; Game Boy=Game Boy; rzutki=Darts; bumerang=Boomerang; kulki szklane=Marble (toy); sprężyna Slinky=Slinky; piłkarzyki=Table football;
        tryktrak backgammon=Backgammon; kalejdoskop=Kaleidoscope; mahjong=Mahjong; proca=Slingshot; kolejka elektryczna=Rail transport modelling""",
    "Fast food i dania świata": """
        hamburger=Hamburger; hot dog=Hot dog; frytki=French fries; pizza=Pizza; kebab=pl:Kebab; nuggetsy=Chicken nugget; tortilla burrito=Burrito; taco=Taco;
        nachos=Nachos; quesadilla=Quesadilla; sushi=Sushi; ramen=Ramen; pad thai=Pad thai; pho=Pho; sajgonki=Spring roll; curry=Curry; samosa=Samosa; falafel=Falafel;
        hummus=Hummus; paella=Paella; gazpacho=Gazpacho; fish and chips=Fish and chips; musaka=Moussaka; suwlaki=Souvlaki; sałatka grecka=Greek salad;
        lasagne=Lasagna; risotto=Risotto; carpaccio=Carpaccio; fondue=Fondue; ratatouille=Ratatouille; kuskus=Couscous; kimchi=Kimchi; tempura=Tempura;
        krążki cebulowe=Onion ring; popcorn=Popcorn;  szakszuka=Shakshouka; onigiri=Onigiri""",
    "Makarony i pieczywo": """
        spaghetti=Spaghetti; penne=Penne; fusilli świderki=Fusilli; farfalle kokardki=Farfalle; tagliatelle=Tagliatelle;  ravioli=Ravioli;
        tortellini=Tortellini; gnocchi=Gnocchi; conchiglie muszelki=Conchiglie; rigatoni=Rigatoni; cannelloni=Cannelloni; orzo=Orzo; orecchiette uszka=Orecchiette;
        makaron kolanka=Macaroni; makaron ryżowy=Rice noodles; makaron udon=Udon; makaron soba=Soba; bagietka=Baguette; ciabatta=Ciabatta; focaccia=Focaccia; pita=Pita; naan=Naan;
        bajgiel=Bagel; chałka=Challah; precel=Pretzel; chleb razowy=Rye bread; chleb tostowy=Sliced bread; maca=Matzo; pumpernikiel=Pumpernickel; grissini paluszki=Breadstick;
        tortilla=Tortilla; kajzerka=Kaiser roll; grzanki=Crouton; podpłomyk lawasz=Lavash""",
    "Zamki i pałace w Polsce": """
        Malbork=Malbork Castle; Wawel=Wawel Castle; Zamek Królewski w Warszawie=Royal Castle, Warsaw; Wilanów=Wilanów Palace; Książ=Książ; Moszna=Moszna Castle;
        Łańcut=Łańcut Castle; Pałac na Wyspie (Łazienki)=Łazienki Palace; Czocha=Czocha Castle; Niedzica=Niedzica Castle; Ogrodzieniec=Ogrodzieniec Castle; Krzyżtopór=Krzyżtopór;
        Kórnik=Kórnik Castle; Gołuchów=Gołuchów Castle; Rogalin=pl:Pałac w Rogalinie; Pieskowa Skała=Pieskowa Skała; Krasiczyn=Krasiczyn Castle; Baranów Sandomierski=Baranów Sandomierski Castle;
        Nieborów=pl:Pałac w Nieborowie; Pszczyna=pl:Zamek w Pszczynie; Chęciny=pl:Zamek Królewski w Chęcinach; Chojnik=Chojnik Castle; Bolków=pl:Zamek Bolków; Lublin=Lublin Castle;
        Gniew=pl:Zamek w Gniewie; Kwidzyn=pl:Zamek w Kwidzynie;  Zamek Książąt Pomorskich w Szczecinie=Ducal Castle, Szczecin; Bobolice=pl:Zamek w Bobolicach;
        Czorsztyn=pl:Zamek w Czorsztynie; Pałac Branickich w Białymstoku=Branicki Palace, Białystok; Pałac Kultury i Nauki=Palace of Culture and Science; Kozłówka=Kozłówka Palace;
        Lidzbark Warmiński=Lidzbark Castle; Bytów=pl:Zamek w Bytowie; Janowiec=pl:Zamek w Janowcu;  Ojców=pl:Zamek w Ojcowie""",
    "Stolice": """
        Paryż=Paris; Londyn=London; Rzym=Rome; Berlin=Berlin; Madryt=Madrid; Lizbona=Lisbon; Praga=Prague; Budapeszt=Budapest; Wiedeń=Vienna; Ateny=Athens; Moskwa=Moscow; Kijów=Kyiv;
        Wilno=Vilnius; Ryga=Riga; Tallinn=Tallinn; Sztokholm=Stockholm; Kopenhaga=Copenhagen; Oslo=Oslo; Helsinki=Helsinki; Reykjavik=Reykjavík; Amsterdam=Amsterdam; Bruksela=Brussels;
        Dublin=Dublin; Waszyngton=Washington, D.C.; Tokio=Tokyo; Pekin=Beijing; Seul=Seoul; Bangkok=Bangkok; Kair=Cairo; Hawana=Havana; Buenos Aires=Buenos Aires; Brasília=Brasília;
        Kuala Lumpur=Kuala Lumpur; Abu Zabi=Abu Dhabi; Jerozolima=Jerusalem; Bratysława=Bratislava; Meksyk=Mexico City; Watykan=Vatican City; Valletta=Valletta; Singapur=Marina Bay, Singapore""",
    "Mitologia": """
        Zeus=Zeus; Posejdon=Poseidon;  Atena=Athena; Afrodyta=Aphrodite; Apollo=Apollo; Artemida=Artemis; Ares=Ares; Hermes=Hermes; Dionizos=Dionysus; Herakles=Heracles;
        Meduza=Medusa; Minotaur=Minotaur; Cerber=Cerberus; Pegaz=Pegasus; centaur=Centaur; cyklop Polifem=Polyphemus; Hydra=Lernaean Hydra; Ikar=Icarus; Syzyf=Sisyphus; Prometeusz=Prometheus Bound (Rubens);
        Atlas=Atlas (mythology); syreny=Siren (mythology); Narcyz=Narcissus (mythology);  Eros Kupidyn=Cupid; Sfinks=Great Sphinx of Giza; Anubis=Anubis; Horus=Horus; Ra=Ra; Ozyrys=Osiris; Bastet=Bastet;
        Thor=Thor; Odyn=Huginn and Muninn; Loki=Loki; koń trojański=Trojan Horse; Chimera=Chimera (mythology); Pandora=Pandora;  satyr=Satyr; Gryf=Griffin; Feniks=Phoenix (mythology);
        Romulus i Remus=Capitoline Wolf; Ganeśa=Ganesha; Śiwa=Shiva""",
    "Zagraniczni muzycy": """
        Michael Jackson=Michael Jackson; Madonna=Madonna; Elvis Presley=Elvis Presley; Freddie Mercury=Freddie Mercury; David Bowie=David Bowie; Elton John=Elton John; Beyoncé=Beyoncé; Rihanna=Rihanna;
        Lady Gaga=Lady Gaga; Taylor Swift=Taylor Swift; Adele=Adele; Ed Sheeran=Ed Sheeran; Justin Bieber=Justin Bieber; Shakira=Shakira; Eminem=Eminem; Snoop Dogg=Snoop Dogg; 
        Bob Marley=Bob Marley; Whitney Houston=Whitney Houston; Tina Turner=Tina Turner; Amy Winehouse=Amy Winehouse; Billie Eilish=Billie Eilish; Dua Lipa=Dua Lipa; Harry Styles=Harry Styles; Bruno Mars=Bruno Mars;
        Ariana Grande=Ariana Grande; Katy Perry=Katy Perry; Britney Spears=Britney Spears; Jennifer Lopez=Jennifer Lopez; Céline Dion=Celine Dion; Mick Jagger=Mick Jagger; Paul McCartney=Paul McCartney; John Lennon=John Lennon;
        Jimi Hendrix=Jimi Hendrix; Ozzy Osbourne=Ozzy Osbourne; Bono=Bono; Sting=Sting (musician); Frank Sinatra=Frank Sinatra;  The Beatles=The Beatles; Coldplay=Coldplay; Kiss=Kiss (band)""",
    "PRL": """
        saturator=pl:Saturator; syfon=pl:Syfon (naczynie); pralka Frania=pl:Frania; Fiat 126p=Fiat 126; Syrena=FSO Syrena; Warszawa=FSO Warszawa; Żuk=FSC Żuk; Nysa=pl:ZSD Nysa; autobus Jelcz (ogórek)=pl:Jelcz 043;
         motorower Komar=pl:Komar (motorower); motorynka=pl:Romet Pony; WSK=pl:WSK (motocykl); rower Wigry=pl:Wigry 3; kartki na żywność=pl:Reglamentacja towarów w PRL; meblościanka=pl:Meblościanka;
        blok z wielkiej płyty=pl:Wielka płyta;   Bambino (gramofon)=pl:Bambino (gramofon); radio Kasprzak=pl:Kasprzak (magnetofon); ZOMO=ZOMO; 
        wyrób czekoladopodobny=pl:Wyrób czekoladopodobny; oranżada=pl:Oranżada; Ptasie mleczko=Ptasie mleczko;  
        Edward Gierek=Edward Gierek; Wojciech Jaruzelski=Wojciech Jaruzelski; Władysław Gomułka=Władysław Gomułka; trzepak=pl:Trzepak; Ursus=pl:Ursus C-330; paprykarz szczeciński=pl:Paprykarz szczeciński;
         telewizor Rubin=pl:Rubin (telewizor);   maszyna do pisania Łucznik=pl:Łucznik; aparat Smiena=Smena (camera)""",
}.items()}

_FLAGS = _pairs("""
    Niemcy=Germany; Francja=France; Włochy=Italy; Hiszpania=Spain; Portugalia=Portugal; Szwecja=Sweden; Norwegia=Norway; Finlandia=Finland; Dania=Denmark;
    Grecja=Greece; Szwajcaria=Switzerland; Czechy=the Czech Republic; Ukraina=Ukraine; Chorwacja=Croatia; Albania=Albania; Turcja=Turkey; Izrael=Israel;
    Japonia=Japan; Korea Południowa=South Korea; Indie=India; Nepal=Nepal; Wietnam=Vietnam; Kazachstan=Kazakhstan; Kanada=Canada; Meksyk=Mexico;
    Brazylia=Brazil; Argentyna=Argentina; Jamajka=Jamaica; Kuba=Cuba; Republika Południowej Afryki=South Africa; Egipt=Egypt; Kenia=Kenya; Maroko=Morocco; Australia=Australia;
    Arabia Saudyjska=Saudi Arabia; Cypr=Cyprus; Islandia=Iceland; Irlandia=Ireland; Belgia=Belgium; Gruzja=Georgia; Urugwaj=Uruguay; Sri Lanka=Sri Lanka""")

_SIGNS = _pairs("""
    niebezpieczny zakręt w prawo=A-1; skrzyżowanie z drogą podporządkowaną=A-6a; ustąp pierwszeństwa=A-7; skrzyżowanie o ruchu okrężnym=A-8;
    przejazd kolejowy z zaporami=A-9; przejazd kolejowy bez zapór=A-10; próg zwalniający=A-11a; zwężenie jezdni dwustronne=A-12a; roboty na drodze=A-14; śliska jezdnia=A-15;
    przejście dla pieszych (ostrzeżenie)=A-16; dzieci=A-17; zwierzęta gospodarskie=A-18a; zwierzęta dzikie=A-18b; sygnały świetlne=A-29; inne niebezpieczeństwo=A-30;
    zakaz ruchu w obu kierunkach=B-1; zakaz wjazdu=B-2; stop=B-20; zakaz skrętu w lewo=B-21; zakaz zawracania=B-23; zakaz wyprzedzania=B-25; zakaz postoju=B-35;
    zakaz zatrzymywania się=B-36; zakaz ruchu pieszych=B-41; ruch okrężny=C-12; droga dla rowerów=C-13; droga dla pieszych=C-16;
    droga z pierwszeństwem=D-1; droga jednokierunkowa=D-3; droga bez przejazdu=D-4a; przejście dla pieszych=D-6; parking=D-18; strefa zamieszkania=D-40""")

_ARMS = ("Warszawa Kraków Poznań Gdańsk Wrocław Łódź Szczecin Lublin Katowice Białystok Gdynia Częstochowa Radom Toruń Kielce Rzeszów Olsztyn "
         "Bydgoszcz Opole Sopot Gniezno Zakopane Płock Elbląg Tarnów Legnica Kalisz Koszalin Słupsk Leszno Konin Chorzów Zamość").split()

# odpowiedź -> konkretny plik w Wikimedia Commons
FILES = {
    # Zdjęcia wybrane ręcznie, bo główne zdjęcie artykułu nie nadawało się do quizu
    'Owoce i warzywa': {
        'pasternak': 'Parsnips.JPG',
        'marakuja': 'Passion_fruits_-_whole_and_halved.jpg',
        'kiwi': 'Kiwi_aka.jpg',
        'szparagi': 'Spargel_-_Asparagus.jpg',
    },
    'Polskie potrawy': {
        'golonka': 'Eisbein-2.jpg',
        'żurek': 'Żurek_(Żur,_Barszcz_biały).jpg',
    },
    'Ciasta i desery': {
        'fontanna czekoladowa': 'Small_Chocolate_Fountain.JPG',
        'lody': 'Ice_Cream_dessert_02.jpg',
    },
    'Zabytki świata': {
        'Luwr': 'Louvre_museum_01.jpg',
    },
    'Narzędzia': {
        'betoniarka': 'Cement_mixer2_(cropped).jpg',
        'imadło': "An_engineer's_vise.jpg",
        'kosa': 'Sense_(Werkzeug).jpg',
        'widły': 'July_2006_781.jpg',
        'wiertarka': 'Bosch_PSB_550_RE_drill.JPG',
        'dłuto': 'Chisel_wood_24mm.jpg',
        'grabie': 'SoilRake.jpg',
        'wałek malarski': 'Farbenroller.jpg',
    },
    'Kwiaty i rośliny': {
        'mniszek lekarski': 'DandelionFlower.jpg',
        'hortensja': 'Hydrangea_Macrophylla_03.jpg',
        'róża': 'Rose_Papa_Meilland.jpg',
    },
    'Zwierzęta świata': {
        'ryś': 'Lynx_lynx_1_(Martin_Mecnarowski).jpg',
    },
    'Dyscypliny sportowe': {
        'łyżwiarstwo figurowe': '2020-01-11_Ice_Dance_Rhythm_Dance_(2020_Winter_Youth_Olympics)_by_Sandro_Halank–0220.jpg',
    },
    'Sportowcy': {
        'Anita Włodarczyk': 'Anita_Włodarczyk_Berlin_2009.JPG',
        'Michael Jordan': 'Steve_Lipfosky_--_Michael_Jordan_(1997)_(cropped)_3x4.jpg',
        'Diego Maradona': 'Maradona-Mundial_86_con_la_copa.JPG',
    },
    'Postacie historyczne': {
        'Lech Wałęsa': 'Lech_Walesa_-_2009.jpg',
    },
    'Słynne obrazy': {
        'Napoleon przekraczający Alpy': 'David_-_Napoleon_crossing_the_Alps_-_Malmaison2.jpg',
    },
    'Części samochodowe': {
        'drzwi': "'34 chrysler airflow doors open.JPG",
        'fotel': 'Ferrari 360 Spider F1 - Flickr - The Car Spy (14).jpg',
        'kable rozruchowe': 'Booster cables.jpg',
        'kierownica': '1976 AMC Matador coupe cocoa fl-sw.jpg',
        'kierunkowskaz': 'Detail tramvaje2.jpg',
        'kołpak': 'Lancer Hubcap.jpg',
        'maska': 'Bonnet raised Saab 9-5.JPG',
        'silnik': '1989 Toyota 1UZ-FE Type engine rear.jpg',
        'wentylator chłodnicy': 'Radiator Fan of Locomotive Prime Mover.jpg',
        'wycieraczki': '2008-04-24 Windshield wiper parts.jpg',
    },
    'Instrumenty muzyczne': {
        'tamburyn': 'Tambourine 126 (13514147834).jpg',
        'gitara elektryczna': '2019 Gibson 1959 reissue.jpg',
        'banjo': 'Gold Tone Long Neck Banjo.jpg',
        'harfa': 'Camac Harp, France, belonging to Máire Ní Chathasaigh 2026-10-08-08.jpg',
        'kalimba': 'Mbira1.png',
        'werbel': 'Snare drum strainer.jpg',
        'wiolonczela': 'Cello KSG 9829 PK.jpg',
        'fortepian': "Steinway & Sons concert grand piano, model D-274, manufactured at Steinway's factory in Hamburg, Germany.png",
        'pianino': 'Piano droit Weinbach (2).jpg',
    },
    'Sprzęty i gadżety kuchenne': {
        'kubek termiczny': 'TermoLogoWiki.jpg',
        'patelnia grillowa': 'Grillpan1.jpg',
        'ociekacz do naczyń': 'Diskställ.jpg',
        'otwieracz do słoików': 'Preserving jar opener - patended by Havolit - 1950s 2022-05-27 (focus stack).jpg',
        'blacha do pieczenia': 'Altes Backblech.JPG',
        'foremka do lodu': 'Eiswuerfelform-silikon.jpg',
        'ostrzałka do noży': '18-03-25-Küchenutensil-DSCF1421.jpg',
        'tortownica': 'BaseAndWall.jpg',
        'praska do ziemniaków': 'Kartoffelquetsche (01).JPG',
        'opiekacz do kanapek': 'Gastoaster.jpg',
        'termometr kuchenny': 'Bratenthermometer-1.jpg',
        'trzepaczka spiralna': 'Twirl whisk.jpg',
    },
    'Sery': {
        'halloumi': 'Grilled Halloumi.jpg',
        'ser z niebieską pleśnią (rokpol)': 'Bleu de Gex.jpg',
    },
    'Politycy': {
        'Jarosław Kaczyński': '01 Jarosław Kaczyński przemawia podczas odsłonięcia pomnika Lecha Kaczyńskiego.jpg',
        'Mateusz Morawiecki': 'Mateusz Morawiecki (54349211311).jpg',
        'Giorgia Meloni': 'Italian PM Giorgia Meloni (16 September 2024).jpg',
    },
    'Miejsca w Poznaniu': {
        'Cytadela': 'Abakany Cytadela Poznan 2.jpg',
        'Stary Browar': '2025 Poznań, Centrum Handlu, Sztuki i Biznesu Stary Browar.jpg',
        'kampus Morasko': 'Chemicum Novum Poznan sty 2017.jpg',
        'park Sołacki': 'Park Sołacki Jesień RB1.JPG',
        'plac Mickiewicza (Poznańskie Krzyże)': 'Monument to the Victims of June 1956 and Adam Mickiewicz Square, Poznań, Poland.jpg',
        'rondo Kaponiera': '2008-09 Poznan Rondo Kaponiera.JPG',
        'wieża RTV Piątkowo': 'Piatkowo wieze RTV.jpg',
        'Targi Poznańskie': 'Pałac targowy MPT.jpg',
    },
    'W jakim to województwie': {
        'lubuskie (winnice)': 'ZG-Palmiarnia Zielonogórska.JPG',
        'pomorskie (Hel)': 'Hel Panorama PółnocnyWschód.jpg',
        'pomorskie (Łeba, wydmy)': 'Ruchome wydmy - Słowiński Park Narodowy 02.jpg',
        'świętokrzyskie (Łysica)': 'Łysica krzyż IMG 20230716.jpg',
    },
    'Wydarzenia': {
        'Eurowizja': 'The Flag Parade at the Eurovision Song Contest 2018.jpg',
        'powstanie warszawskie': '20080809 mokotow 44 reenactment IMG 2837.jpg',
        'pożary w Australii': 'Bushfire destroys house.jpg',
        'pogrzeb papieża': 'Pope johnpaul funeral politics.jpeg',
        'Roland Garros': 'Swiatek RG21 (22) (51376077666).jpg',
        'zaprzysiężenie prezydenta': 'Andrzej Duda Bogdan Borusewicz Małgorzata Kidawa-Błońska Zgromadzenie Narodowe 6 sierpnia 2015 02.JPG',
        'Euro 2012': 'Euro 2012.jpg',
        'wręczenie Nagrody Nobla': 'Horbjorn Jagland presents President Barack Obama with the Nobel Prize medal and diploma.jpg',
        'Black Lives Matter': 'BLM IMG 7663 (50095618132).jpg',
    },
    "Polscy artyści muzyczni": {
        'Kora': 'Kora von Maanam beim Fest Karlsruhe 1985.jpg',
        'Sylwia Grzeszczak': 'Sylwia Grzeszczak Wrocław.jpg',
        'Zenon Martyniuk': 'Zenon Martyniuk 2016.jpg',
        'Sławomir': 'Slawomir Pawel Zapala - Days of Myślibórz 2022.jpg',
    },
    'Owady i robaki': {
        'karaluch': 'American-cockroach.jpg',
        'szerszeń': 'Vespa Siberia.jpg',
        'jelonek rogacz': 'Cerf-volant MHNT male et femelle.jpg',
        'pijawka': 'ErpobdellaOctoculata wwalas 01.JPG',
        'stonoga': 'Common Shiny Woodlouse (30538333473).jpg',
    },
    'Ryby i morskie stworzenia': {
        'węgorz': 'Anguilla rostrata GLERL 1.jpg',
        'śledź': 'Clupea harengus Gervais.jpg',
        'żabnica': 'Angler fish.jpg',
    },
    'Aktorzy': {
        'Johnny Depp': 'Johnny Depp Alice Through the Looking Glass premiere.jpg',
        'Sylvester Stallone': 'Sylvester-Stallone-2014-3.jpg',
        'Emma Watson': 'Emma Watson 2012 Shankbone.JPG',
        'Tomasz Kot': 'Tomasz Kot (38299848441) (cropped).jpg',
        'Piotr Adamczyk': 'Piotr Adamczyk 2012.jpg',
        'Marek Kondrat': 'Marek Kodrat.jpg',
        'Małgorzata Kożuchowska': 'Małgorzata Kożuchowska (2018) 2.jpg',
        'Agnieszka Dygant': 'Agnieszka Dygant 2017.jpg',
    },
    'Zawody': {
        'barman': 'Barkeeper Shaking.jpg',
        'kelner': 'Día del trabajador (8683652093).jpg',
        'kominiarz': 'Schornsteinfeger, Wanfried, Deutschland, IMG 8113 edit.jpg',
        'kucharz': "William Orpen Le Chef de l'Hôtel Chatham, Paris.jpg",
        'lekarz': 'Standardized-Patient-Program-examining-t he-abdomen.jpg',
        'listonosz': 'Hofstede0014.jpg',
        'szewc': 'Schuhmacher Ausputzmaschine.jpg',
        'rybak': 'Isla Juan Fernandez- Langostas (Lobsters).jpg',
    },
    'Przyprawy i zioła': {
        'anyż gwiazdkowy': 'Dried Star Anise Fruit Seeds.jpg',
        'goździki': 'ClovesDried.jpg',
        'papryka': 'Pimenton-ahumado-candeleda.jpg',
        'pieprz': 'Pepper 1.JPG',
        'ziele angielskie': 'AllspiceSeeds.jpg',
        'kminek': 'Kümmel 2012-07-08-9523.jpg',
        'kumin': 'Cumin-spice.jpg',
        'kolendra': 'A scene of Coriander leaves.JPG',
        'czosnek': 'Garlic bulbs and cloves.jpg',
        'imbir': 'Ginger on Dark Board.jpg',
        'koperek': 'Anethum graveolens 001.JPG',
        'kurkuma': 'Curcuma longa roots.jpg',
        'wanilia': 'Vanilla 6beans.JPG',
        'pietruszka': 'Petersilie Kraus.jpg',
        'szczypiorek': 'Cocinando.jpg',
    },
    'Zabawki i gry': {
        'klocki LEGO': '2025-12-01 19 38 23 A giant lego fort within Kids Empire Warminster in Warminster Township, Bucks County, Pennsylvania.jpg',
        'lalka Barbie': 'Barbie Doll Display at Barbie Expo Les Cours Mont-Royal.jpg',
        'Furby': '1998 Furby yayyyy.jpg',
        'Jenga': '2012-06-23 A human size jenga tower.jpg',
        'hulajnoga': 'Monopatin celeste.JPG',
    },
    'Fast food i dania świata': {
        'popcorn': '0842Malolos Historic Town Center Bulacan Landmarks 01.jpg',
    },
    'Makarony i pieczywo': {
        'fusilli świderki': '(Pasta) by David Adam Kess (pic.1).jpg',
        'maca': '3matzot.jpg',
    },
    'Stolice': {
        'Watykan': '078PzaSPietro.jpg',
        'Helsinki': 'Dom in Helsinki 01.jpg',
        'Kijów': '17-07-02-Maidan Nezalezhnosti RR74346.jpg',
    },
    'Mitologia': {
        'Meduza': 'Medusa by Caravaggio.jpg',
        'koń trojański': 'Tr can trpf.jpg',
        'Ikar': 'Draper Herbert James Mourning for Icarus.jpg',
    },
    'Zagraniczni muzycy': {
        'David Bowie': 'David Bowie (1987).jpg',
    },
    'PRL': {
        'syfon': 'Vashon Island Coffee Roasterie - old siphon 01.jpg',
        'radio Kasprzak': 'Kasprzak RM 222 Unitra.jpg',
        'maszyna do pisania Łucznik': 'Maszyna do pisania Łucznik 1304.JPG',
        'ZOMO': 'Stan wojenny w Polsce - 1981-1983 - 09.JPG',
    },
    "Flagi państw": {a: f"Flag of {c}.svg" for a, c in _FLAGS.items()},
    "Znaki drogowe": {a: f"Znak {c}.svg" for a, c in _SIGNS.items()},
    "Herby polskich miast": {m: f"POL {m} COA.svg" for m in _ARMS},
}

# odpowiedź -> ilustracja z przezroczystym tłem, z której powstaje czarna sylwetka
SILHOUETTES = {
    'Narządy (kształty)': {
        'mózg': '201405 cerebrum.png', 'serce': '201405 heart.png', 'płuca': '201405 lung.png', 'wątroba': '201405 liver.png',
        'żołądek': '201405 stomach.png', 'nerki': '201405 kidney.png', 'trzustka': '201405 pancreas.png', 'śledziona': '201405 spleen.png',
        'jelita': '201405 intestines.png', 'jelito grube': '201405 colon.png', 'pęcherz moczowy': '201405 bladder.png', 'macica': '201405 uterus.png',
        'tarczyca': '201405 thyroid gland.png', 'grasica': '201405 thymus.png', 'kość': '201405 bone.png', 'kręgosłup': '201405 spinal.png',
        'oko': 'Eye.svg', 'czaszka': 'Detailed skull line art.svg',
    },
}

EMOJI = {
    "Emoji - książki": {
        "Mały Książę (Antoine de Saint-Exupéry)": "🤴🌹🦊", "Pan Tadeusz (Adam Mickiewicz)": "🐻📯🍄⚔🌾", "Lalka (Bolesław Prus)": "🎎🏬💔",
        "Quo vadis (Henryk Sienkiewicz)": "❓🚶✝🔥🏛", "Krzyżacy (Henryk Sienkiewicz)": "✝🛡⚔🏰", "W pustyni i w puszczy (Henryk Sienkiewicz)": "👦👧🏜🌴🐘",
        "Chłopi (Władysław Reymont)": "👨‍🌾🌾🐄🍂", "Balladyna (Juliusz Słowacki)": "👭🍓🔪👑⚡", "Zemsta (Aleksander Fredro)": "🧱😡👴👴💒",
        "Solaris (Stanisław Lem)": "👨‍🚀🪐🌊🧠", "Wiedźmin (Andrzej Sapkowski)": "🐺⚔⚔👹💰", "Akademia Pana Kleksa (Jan Brzechwa)": "🏫👨‍🏫🎩🐦",
        "Lokomotywa (Julian Tuwim)": "🚂💨🥵", "Kubuś Puchatek (A. A. Milne)": "🐻🍯🐷", "Alicja w Krainie Czarów (Lewis Carroll)": "👧🐇🕳🎩🍵",
        "Romeo i Julia (William Szekspir)": "👦💕👧☠", "Hamlet (William Szekspir)": "🤴💀❓👻", "Don Kichot (Miguel de Cervantes)": "🐴🤺💨🎡",
        "Moby Dick (Herman Melville)": "🐋⚪🚢😡", "Stary człowiek i morze (Ernest Hemingway)": "👴🌊🎣🐟", "Zbrodnia i kara (Fiodor Dostojewski)": "🪓👵➡⛓",
        "Folwark zwierzęcy (George Orwell)": "🐷👑🐴🐔🏚", "Rok 1984 (George Orwell)": "👁📺👨🔢", "Dracula (Bram Stoker)": "🧛🩸🏰🦇",
        "Frankenstein (Mary Shelley)": "👨‍🔬⚡🧟", "Robinson Crusoe (Daniel Defoe)": "🚢💥🏝🧔", "W 80 dni dookoła świata (Juliusz Verne)": "🎩🌍🎈🚂📅",
        "20 000 mil podmorskiej żeglugi (Juliusz Verne)": "🌊⬇🚢🦑", "Dziewczynka z zapałkami (Hans Christian Andersen)": "👧🔥❄😢", "Brzydkie kaczątko (Hans Christian Andersen)": "🦆😢➡🦢",
        "Opowieść wigilijna (Charles Dickens)": "🎄👴💰👻👻👻", "Morderstwo w Orient Expressie (Agatha Christie)": "🚂🔪🕵❄", "Pies Baskerville'ów (Arthur Conan Doyle)": "🕵🐕🌫😱",
        "Imię róży (Umberto Eco)": "📛🌹⛪📚", "Kod Leonarda da Vinci (Dan Brown)": "🔐🎨🖼⛪", "Igrzyska śmierci (Suzanne Collins)": "🏹👧🔥☠", "Charlie i fabryka czekolady (Roald Dahl)": "👦🎫🏭🍫",
        "Przeminęło z wiatrem (Margaret Mitchell)": "💨👋👗🔥"},
    "Emoji - filmy i bajki": {
        "Król Lew": "🦁👑", "Gdzie jest Nemo": "🔍🐠", "Titanic": "🚢🧊💔", "Kevin sam w domu": "🏠👦🎄", "Shrek": "👹🧅🐴", "Spider-Man": "🕷👨",
        "Batman": "🦇👨", "Harry Potter": "🧙👦⚡", "Władca Pierścieni": "🧙💍🌋", "Gwiezdne wojny": "⭐⚔", "Park Jurajski": "🦖🏞", "Szczęki": "🦈🏊😱",
        "Kraina lodu": "❄👭⛄", "Kopciuszek": "👠🕛🎃", "Królewna Śnieżka": "👸🍎👨👨👨👨👨👨👨", "Piękna i Bestia": "👸🌹👹", "Mała syrenka": "🧜🦀🐟",
        "Odlot": "🏠🎈👴", "Ratatuj": "🐀👨‍🍳🍲", "Pinokio": "👦🤥🐋", "Czerwony Kapturek": "👧🧺🐺👵", "Trzy świnki": "🐷🐷🐷🐺🏠", "King Kong": "🦍🏙✈",
        "Zmierzch": "🧛💘👧🐺", "Forrest Gump": "🏃🍫🍤", "Matrix": "💊🔴🔵🕶", "Pogromcy duchów": "👻🚫🔫", "Kung Fu Panda": "🥋🐼", "101 dalmatyńczyków": "💯➕☝🐶",
        "Toy Story": "🤠🚀🧸", "Jaś i Małgosia": "👦👧🍪🏠🧙", "Kot w butach": "🐱👢", "Piraci z Karaibów": "🏴🚢💀", "Planeta Małp": "🌍🐒", "Epoka lodowcowa": "🧊🐘🐿🌰"},
    "Emoji - przysłowia": {
        "Gdyby kózka nie skakała, to by nóżki nie złamała": "🐐🤸🦵💥", "Gdzie kucharek sześć, tam nie ma co jeść": "👩👩👩👩👩👩🍲❌",
        "Kto rano wstaje, temu Pan Bóg daje": "🌅⏰🙏🎁", "Bez pracy nie ma kołaczy": "🚫💼🚫🍞", "Nie wszystko złoto, co się świeci": "❌🥇✨",
        "Jak kot z psem": "🐱⚔🐶", "Apetyt rośnie w miarę jedzenia": "😋📈🍽", "Czas to pieniądz": "⏰➡💰", "Mowa jest srebrem, a milczenie złotem": "🗣🥈🤐🥇",
        "Nie chwal dnia przed zachodem słońca": "🚫👏📅🌇", "Gdy kota nie ma, myszy harcują": "🚫🐱🐭🐭💃", "Darowanemu koniowi w zęby się nie zagląda": "🎁🐴🦷🚫👀",
        "Jedna jaskółka wiosny nie czyni": "☝🐦🚫🌷", "Niedaleko pada jabłko od jabłoni": "🍎⬇🌳", "Prawdziwych przyjaciół poznaje się w biedzie": "👬🔍💸😢",
        "Kto pod kim dołki kopie, ten sam w nie wpada": "👨⛏🕳😱", "Gość w dom, Bóg w dom": "🚶🏠🙏🏠", "W zdrowym ciele zdrowy duch": "💪🍏👻👍",
        "Uderz w stół, a nożyce się odezwą": "👊🍽✂🗣", "Wszystkie drogi prowadzą do Rzymu": "🛣🛣🛣➡🍕🏛", "Co dwie głowy, to nie jedna": "👨👩🧠🧠👍",
        "Kropla drąży skałę": "💧💧💧🗿", "Nie dziel skóry na niedźwiedziu": "🚫✂🐻", "Nosił wilk razy kilka, ponieśli i wilka": "🐺🎒🔁👥🐺",
        "Cicha woda brzegi rwie": "🤫🌊🏖💥", "Dzieci i ryby głosu nie mają": "👶🐟🤐", "Ucz się, ucz, bo nauka to potęgi klucz": "📚🤓💪🔑"},
}

# rok -> wydarzenie; na slajdzie jest wydarzenie, a rok jest odpowiedzią
YEARS = {
    476: 'upadek cesarstwa zachodniorzymskiego',
    966: 'chrzest Polski',
    1025: 'koronacja Bolesława Chrobrego',
    1410: 'bitwa pod Grunwaldem',
    1492: 'Kolumb dociera do Ameryki',
    1569: 'unia lubelska',
    1683: 'odsiecz wiedeńska',
    1772: 'I rozbiór Polski',
    1789: 'zburzenie Bastylii',
    1791: 'Konstytucja 3 maja',
    1795: 'III rozbiór Polski',
    1815: 'bitwa pod Waterloo',
    1830: 'wybuch powstania listopadowego',
    1863: 'wybuch powstania styczniowego',
    1912: 'zatonięcie Titanica',
    1914: 'wybuch I wojny światowej',
    1918: 'odzyskanie niepodległości przez Polskę',
    1920: 'Bitwa Warszawska',
    1939: 'wybuch II wojny światowej',
    1944: 'wybuch powstania warszawskiego',
    1945: 'bomba atomowa na Hiroszimę',
    1963: "zabójstwo Johna F. Kennedy'ego",
    1969: 'pierwszy człowiek na Księżycu',
    1978: 'wybór Jana Pawła II na papieża',
    1980: 'powstanie Solidarności',
    1981: 'wprowadzenie stanu wojennego',
    1986: 'katastrofa w Czarnobylu',
    1989: 'upadek muru berlińskiego',
    1997: 'powódź tysiąclecia w Polsce',
    1999: 'wejście Polski do NATO',
    2001: 'zamach na World Trade Center',
    2004: 'wejście Polski do Unii Europejskiej',
    2005: 'śmierć Jana Pawła II',
    2010: 'katastrofa smoleńska',
    2012: 'Euro w Polsce i Ukrainie',
    2020: 'ogłoszenie pandemii COVID-19',
}
