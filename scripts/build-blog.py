#!/usr/bin/env python3
"""Genera las páginas estáticas del blog (/blog/ y sus espejos /es/, /fr/, /it/).

Uso: python3 scripts/build-blog.py   (desde la raíz del repo)

Cada post vive en POSTS (texto en los 4 idiomas). El script escribe:
  - blog/<slug>/index.html + es/ fr/ it/
  - blog/index.html + es/ fr/ it/  (índice de posts)
Después de agregar un post: actualizar sitemap.xml y llms.txt.
"""
import html
import json
import os
import urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://mayabprivatedrivers.com"
LANGS = ["en", "es", "fr", "it"]
WA = "529992005550"


def prefix(lang):
    return "" if lang == "en" else "/" + lang


UI = {
    "en": {
        "locale": "en_US", "home": "Home", "services": "Services", "reviews": "Reviews", "faq": "FAQ",
        "rights": "All rights reserved.", "blog": "Blog",
        "blogTitle": "Mérida travel and expat guides",
        "blogDesc": "Practical guides from a bilingual private driver in Mérida, Yucatán: airport transportation, getting around and day trips.",
        "blogIntro": "Practical notes from the road: how to get around Mérida and the Yucatán Peninsula, written by a local bilingual driver.",
        "readMore": "Read the guide →", "published": "Published", "updated": "Prices checked",
        "sources": "Sources", "waGeneral": "Hi, I saw your Mayab Private Drivers page and I'd like more information.",
    },
    "es": {
        "locale": "es_MX", "home": "Inicio", "services": "Servicios", "reviews": "Reseñas", "faq": "Preguntas",
        "rights": "Todos los derechos reservados.", "blog": "Blog",
        "blogTitle": "Guías de Mérida para viajeros y expats",
        "blogDesc": "Guías prácticas de un chofer privado bilingüe en Mérida, Yucatán: transporte desde el aeropuerto, cómo moverse y paseos de un día.",
        "blogIntro": "Notas prácticas desde el camino: cómo moverse en Mérida y la Península de Yucatán, escritas por un chofer bilingüe local.",
        "readMore": "Leer la guía →", "published": "Publicado", "updated": "Precios revisados",
        "sources": "Fuentes", "waGeneral": "Hola, vi tu página de Mayab Private Drivers y quiero más información.",
    },
    "fr": {
        "locale": "fr_FR", "home": "Accueil", "services": "Services", "reviews": "Avis", "faq": "FAQ",
        "rights": "Tous droits réservés.", "blog": "Blog",
        "blogTitle": "Guides de Mérida pour voyageurs et expatriés",
        "blogDesc": "Guides pratiques d'un chauffeur privé bilingue à Mérida, Yucatán : transport depuis l'aéroport, se déplacer et excursions à la journée.",
        "blogIntro": "Des notes pratiques venues de la route : comment se déplacer à Mérida et dans la péninsule du Yucatán, écrites par un chauffeur bilingue local.",
        "readMore": "Lire le guide →", "published": "Publié le", "updated": "Prix vérifiés",
        "sources": "Sources", "waGeneral": "Bonjour, j'ai vu votre page Mayab Private Drivers et j'aimerais en savoir plus.",
    },
    "it": {
        "locale": "it_IT", "home": "Home", "services": "Servizi", "reviews": "Recensioni", "faq": "FAQ",
        "rights": "Tutti i diritti riservati.", "blog": "Blog",
        "blogTitle": "Guide di Mérida per viaggiatori ed expat",
        "blogDesc": "Guide pratiche di un autista privato bilingue a Mérida, Yucatán: trasporto dall'aeroporto, come spostarsi e gite di un giorno.",
        "blogIntro": "Appunti pratici dalla strada: come spostarsi a Mérida e nella penisola dello Yucatán, scritti da un autista bilingue locale.",
        "readMore": "Leggi la guida →", "published": "Pubblicato il", "updated": "Prezzi verificati",
        "sources": "Fonti", "waGeneral": "Ciao, ho visto la pagina Mayab Private Drivers e vorrei maggiori informazioni.",
    },
}

DATE_FMT = {
    "en": lambda y, m, d: f"{['January','February','March','April','May','June','July','August','September','October','November','December'][m-1]} {d}, {y}",
    "es": lambda y, m, d: f"{d} de {['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre'][m-1]} de {y}",
    "fr": lambda y, m, d: f"{d} {['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][m-1]} {y}",
    "it": lambda y, m, d: f"{d} {['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre'][m-1]} {y}",
}


def fmt_date(lang, iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return DATE_FMT[lang](y, m, d)


SOURCES_AIRPORT = [
    ("Por Esto, 11 Mar 2026", "https://www.poresto.com/yucatan/merida/2026/3/11/costo-de-viaje-del-aeropuerto-de-merida-al-centro-historico-taxis-va-y-ven-y-apps-de-plataforma.html"),
    ("Yucatán Magazine, 10 Apr 2026", "https://yucatanmagazine.com/merida-ie-tram-airport-route/"),
    ("Por Esto, 12 Apr 2026", "https://www.poresto.com/yucatan/merida/2026/4/12/se-despide-la-ruta-aeropuerto-del-va-y-ven-en-merida-y-este-sera-su-reemplazo.html"),
]

FLEET_PHOTOS = [
    ("/assets/fleet/kia-niro-flota-frente.webp", {
        "en": "White Kia Niro of Mayab Private Drivers, front view",
        "es": "Kia Niro blanco de Mayab Private Drivers, vista frontal",
        "fr": "Kia Niro blanc de Mayab Private Drivers, vue de face",
        "it": "Kia Niro bianca di Mayab Private Drivers, vista frontale",
    }),
    ("/assets/fleet/kia-niro-flota-perfil.webp", {
        "en": "White Kia Niro of Mayab Private Drivers, side view",
        "es": "Kia Niro blanco de Mayab Private Drivers, vista lateral",
        "fr": "Kia Niro blanc de Mayab Private Drivers, vue de profil",
        "it": "Kia Niro bianca di Mayab Private Drivers, vista laterale",
    }),
]

# Texto de cada post. Cada bloque del cuerpo: ("h2", texto) | ("p", html) | ("ul", [html]) | ("ol", [html]) | ("box", titulo, [html]) | ("photos",)
POSTS = [
    {
        "slug": "merida-airport-transportation",
        "date": "2026-12-26",
        "checked": "2026-12-26",
        "photos": FLEET_PHOTOS,
        "sources": SOURCES_AIRPORT,
        "en": {
            "title": "Mérida Airport (MID) Transportation: A Guide for Expats and Visitors",
            "short": "Mérida airport transportation guide",
            "desc": "How to get from Mérida International Airport (MID) to the Centro or your new home: official taxi, Va y Ven airport bus, Uber and DiDi, rental cars and private drivers. Updated December 2026.",
            "lede": "Your options from Mérida International Airport, what each one costs and the one detail that surprises most newcomers.",
            "wa": "Hi, I'd like to book an airport transfer with Mayab Private Drivers. My flight is: ",
            "ctaTitle": "Landing in Mérida soon?",
            "ctaText": "Send us your flight number, address and how many people and suitcases are coming. We reply with a flat fare, usually within minutes.",
            "ctaWa": "Book on WhatsApp", "ctaQuote": "See our fares by neighborhood",
            "body": [
                ("p", "Mérida International Airport (MID) sits about 8 km south of the Centro Histórico, a 20 to 30 minute drive. Getting out is easy once you know your options. The detail that surprises most newcomers is that Uber, DiDi and InDrive can't pick you up at the terminal door. Here is how each option works at the end of 2026, written by a local bilingual driver who makes this trip regularly."),
                ("box", "The short version", [
                    "<strong>Official airport taxi:</strong> prepaid at a booth in arrivals, priced by zone.",
                    "<strong>Va y Ven airport bus:</strong> electric bus to the Centro, $45 MXN per person.",
                    "<strong>Uber, DiDi or InDrive:</strong> cheapest by car, but you walk with your bags to Avenida Aviación.",
                    "<strong>Private driver:</strong> someone waits for you in arrivals with your name, at a flat fare agreed in advance.",
                ]),
                ("h2", "Official airport taxi"),
                ("p", "After baggage claim, look for the authorized taxi booth (<em>Transporte Terrestre</em>) in the arrivals hall. You give your destination, pay at the booth and hand the ticket to the driver outside. Fares go by zone. The local newspaper Por Esto reported in March 2026 that a ride to the Centro costs up to $300 MXN per person, and that the price rises with distance and the number of passengers. Only take a taxi through the booth, not from someone who approaches you inside the terminal."),
                ("h2", "Va y Ven airport bus"),
                ("p", "Since April 14, 2026, a dedicated Va y Ven route with electric Ie-Tram buses connects the airport with the Centro: Plaza Grande, Santa Ana park, Gran Parque La Plancha and the Convention Center, among other stops. It costs $45 MXN per person, paid with a bank card, a Va y Ven card or a QR ticket from the Va y Ven app. It's the cheapest option and works well if you travel light and are staying in the Centro. Check the app for schedules if you land late at night."),
                ("h2", "Uber, DiDi and InDrive"),
                ("p", "Ride-hailing apps can't pick up at the terminal. You walk out to Avenida Aviación and request your ride there. It's the cheapest way to go by car, but after a long flight, at night, or with several suitcases and kids, that walk is the hard part. You'll also need mobile data or the airport Wi-Fi to book."),
                ("h2", "Rental car"),
                ("p", "Several rental companies have counters at the terminal. A car makes sense if you plan to explore the Peninsula on your own. For your first night in the Centro it's less useful, because parking on the narrow colonial streets is hard to find."),
                ("h2", "Private driver with a name sign"),
                ("p", "With a private driver, your ride is arranged before you land. With Mayab Private Drivers it works like this:"),
                ("ol", [
                    "Send us your flight number, arrival time, address and how many people and suitcases are coming, by WhatsApp, SMS or email.",
                    "We confirm a flat fare per vehicle in writing. Airport parking is already included, so nothing is added at the end.",
                    "A 50% deposit by online card payment (Stripe link) confirms your booking. You pay the rest on the day, in cash or by card on the terminal in the car.",
                    "Your driver waits in the arrivals area with a sign with your name, helps with the bags and walks you to an air-conditioned car for up to 4 passengers.",
                ]),
                ("p", "Your driver is a certified English–Spanish interpreter, which helps when you arrive with questions about your new city."),
                ("photos",),
                ("h2", "Tips if you're moving to Mérida"),
                ("ul", [
                    "<strong>Lots of luggage:</strong> tell us how many suitcases and boxes you're bringing. We'll tell you if everything fits or if you need a second vehicle.",
                    "<strong>Living north or by the coast:</strong> Temozón, Conkal, Cholul, Santa Fe or Progreso are farther out. A fare agreed in advance avoids surprises.",
                    "<strong>Pets:</strong> we also transport pets. Ask us when you book.",
                    "<strong>Your flight out:</strong> book the ride back to the airport too, and follow your airline's advice on how early to arrive.",
                ]),
            ],
        },
        "es": {
            "title": "Transporte desde el aeropuerto de Mérida: guía para expats y visitantes",
            "short": "Guía de transporte del aeropuerto de Mérida",
            "desc": "Cómo llegar del Aeropuerto Internacional de Mérida (MID) al Centro o a tu nueva casa: taxi oficial, ruta Va y Ven al aeropuerto, Uber y DiDi, renta de auto y chofer privado. Actualizado a diciembre de 2026.",
            "lede": "Tus opciones para salir del aeropuerto de Mérida, cuánto cuesta cada una y el detalle que sorprende a casi todos los recién llegados.",
            "wa": "Hola, quiero reservar un transfer del aeropuerto con Mayab Private Drivers. Mi vuelo es: ",
            "ctaTitle": "¿Llegas pronto a Mérida?",
            "ctaText": "Mándanos tu número de vuelo, tu dirección y cuántas personas y maletas vienen. Te respondemos con una tarifa fija, normalmente en minutos.",
            "ctaWa": "Reservar por WhatsApp", "ctaQuote": "Ver nuestras tarifas por colonia",
            "body": [
                ("p", "El Aeropuerto Internacional de Mérida (MID) está a unos 8 km al sur del Centro Histórico, a 20 o 30 minutos en coche. Salir es fácil cuando conoces las opciones. El detalle que sorprende a casi todos los recién llegados es que Uber, DiDi e InDrive no pueden recogerte en la puerta de la terminal. Así funciona cada opción a finales de 2026, contado por un chofer bilingüe local que hace este recorrido con frecuencia."),
                ("box", "En pocas palabras", [
                    "<strong>Taxi oficial del aeropuerto:</strong> se paga por adelantado en un módulo en llegadas, con precio por zona.",
                    "<strong>Ruta Va y Ven al aeropuerto:</strong> camión eléctrico al Centro, $45 MXN por persona.",
                    "<strong>Uber, DiDi o InDrive:</strong> lo más barato en coche, pero caminas con tus maletas hasta la avenida Aviación.",
                    "<strong>Chofer privado:</strong> alguien te espera en llegadas con tu nombre, con una tarifa fija acordada de antemano.",
                ]),
                ("h2", "Taxi oficial del aeropuerto"),
                ("p", "Después de recoger tu equipaje, busca el módulo de taxis autorizados (<em>Transporte Terrestre</em>) en la sala de llegadas. Das tu destino, pagas en el módulo y entregas el boleto al chofer afuera. Las tarifas van por zona. El periódico Por Esto publicó en marzo de 2026 que el viaje al Centro cuesta hasta $300 MXN por persona, y que el precio sube con la distancia y el número de pasajeros. Toma el taxi solo a través del módulo, no con alguien que se te acerque dentro de la terminal."),
                ("h2", "Ruta Va y Ven al aeropuerto"),
                ("p", "Desde el 14 de abril de 2026, una ruta exclusiva del Va y Ven con camiones eléctricos Ie-Tram conecta el aeropuerto con el Centro: Plaza Grande, el parque de Santa Ana, el Gran Parque La Plancha y el Centro de Congresos, entre otras paradas. Cuesta $45 MXN por persona y se paga con tarjeta bancaria, tarjeta Va y Ven o un boleto QR desde la app Va y Ven. Es la opción más barata y funciona bien si viajas ligero y te quedas en el Centro. Revisa los horarios en la app si aterrizas de noche."),
                ("h2", "Uber, DiDi e InDrive"),
                ("p", "Las apps de transporte no pueden recoger en la terminal. Tienes que caminar hasta la avenida Aviación y pedir tu viaje desde ahí. Es la forma más barata de ir en coche, pero después de un vuelo largo, de noche, o con varias maletas y niños, esa caminata es lo más pesado. Además necesitas datos móviles o el wifi del aeropuerto para pedirlo."),
                ("h2", "Renta de auto"),
                ("p", "Varias arrendadoras tienen mostrador en la terminal. Un auto conviene si piensas recorrer la Península por tu cuenta. Para tu primera noche en el Centro sirve menos, porque estacionarse en las calles angostas del centro histórico es difícil."),
                ("h2", "Chofer privado con letrero con tu nombre"),
                ("p", "Con un chofer privado, tu traslado queda listo antes de aterrizar. Con Mayab Private Drivers funciona así:"),
                ("ol", [
                    "Mándanos tu número de vuelo, hora de llegada, dirección y cuántas personas y maletas vienen, por WhatsApp, SMS o correo.",
                    "Te confirmamos por escrito una tarifa fija por vehículo. El estacionamiento del aeropuerto ya va incluido, así que no se agrega nada al final.",
                    "Un anticipo del 50% con pago en línea con tarjeta (liga de Stripe) confirma tu reserva. El resto lo pagas el día del viaje, en efectivo o con tarjeta en la terminal del auto.",
                    "Tu chofer te espera en el área de llegadas con un letrero con tu nombre, te ayuda con las maletas y te acompaña a un auto con aire acondicionado para hasta 4 pasajeros.",
                ]),
                ("p", "Tu chofer es intérprete certificado inglés–español, algo que ayuda cuando llegas con preguntas sobre tu nueva ciudad."),
                ("photos",),
                ("h2", "Consejos si te mudas a Mérida"),
                ("ul", [
                    "<strong>Mucho equipaje:</strong> dinos cuántas maletas y cajas traes. Te decimos si todo cabe o si necesitas un segundo vehículo.",
                    "<strong>Si vives al norte o en la costa:</strong> Temozón, Conkal, Cholul, Santa Fe o Progreso quedan más lejos. Una tarifa acordada de antemano evita sorpresas.",
                    "<strong>Mascotas:</strong> también trasladamos mascotas. Pregúntanos al reservar.",
                    "<strong>Tu vuelo de salida:</strong> reserva también el viaje de regreso al aeropuerto y sigue la recomendación de tu aerolínea sobre con cuánta anticipación llegar.",
                ]),
            ],
        },
        "fr": {
            "title": "Transport depuis l'aéroport de Mérida : guide pour expatriés et voyageurs",
            "short": "Guide du transport à l'aéroport de Mérida",
            "desc": "Comment aller de l'aéroport international de Mérida (MID) au centre ou à votre nouveau logement : taxi officiel, bus Va y Ven de l'aéroport, Uber et DiDi, location de voiture et chauffeur privé. Mis à jour en décembre 2026.",
            "lede": "Vos options pour quitter l'aéroport de Mérida, ce que coûte chacune et le détail qui surprend la plupart des nouveaux arrivants.",
            "wa": "Bonjour, je souhaite réserver un transfert depuis l'aéroport avec Mayab Private Drivers. Mon vol : ",
            "ctaTitle": "Vous arrivez bientôt à Mérida ?",
            "ctaText": "Envoyez-nous votre numéro de vol, votre adresse et le nombre de personnes et de valises. Nous vous répondons avec un tarif fixe, en général en quelques minutes.",
            "ctaWa": "Réserver sur WhatsApp", "ctaQuote": "Voir nos tarifs par quartier",
            "body": [
                ("p", "L'aéroport international de Mérida (MID) se trouve à environ 8 km au sud du centre historique, à 20 ou 30 minutes en voiture. En sortir est simple quand on connaît les options. Le détail qui surprend la plupart des nouveaux arrivants : Uber, DiDi et InDrive ne peuvent pas vous prendre devant le terminal. Voici comment fonctionne chaque option fin 2026, racontée par un chauffeur bilingue local qui fait ce trajet régulièrement."),
                ("box", "En bref", [
                    "<strong>Taxi officiel de l'aéroport :</strong> payé d'avance à un guichet dans le hall des arrivées, prix selon la zone.",
                    "<strong>Bus Va y Ven de l'aéroport :</strong> bus électrique vers le centre, 45 MXN par personne.",
                    "<strong>Uber, DiDi ou InDrive :</strong> le moins cher en voiture, mais vous marchez avec vos bagages jusqu'à l'avenue Aviación.",
                    "<strong>Chauffeur privé :</strong> quelqu'un vous attend aux arrivées avec votre nom, à un tarif fixe convenu à l'avance.",
                ]),
                ("h2", "Taxi officiel de l'aéroport"),
                ("p", "Après la récupération des bagages, cherchez le guichet des taxis autorisés (<em>Transporte Terrestre</em>) dans le hall des arrivées. Vous indiquez votre destination, vous payez au guichet et vous remettez le ticket au chauffeur à l'extérieur. Les tarifs dépendent de la zone. Le journal local Por Esto indiquait en mars 2026 qu'une course vers le centre coûte jusqu'à 300 MXN par personne, et que le prix augmente avec la distance et le nombre de passagers. Ne prenez un taxi que par le guichet, jamais avec quelqu'un qui vous aborde dans le terminal."),
                ("h2", "Bus Va y Ven de l'aéroport"),
                ("p", "Depuis le 14 avril 2026, une ligne Va y Ven dédiée, avec des bus électriques Ie-Tram, relie l'aéroport au centre : Plaza Grande, le parc de Santa Ana, le Gran Parque La Plancha et le Centre des congrès, entre autres arrêts. Elle coûte 45 MXN par personne, à payer par carte bancaire, carte Va y Ven ou billet QR depuis l'application Va y Ven. C'est l'option la moins chère, idéale si vous voyagez léger et logez dans le centre. Vérifiez les horaires dans l'application si vous atterrissez tard le soir."),
                ("h2", "Uber, DiDi et InDrive"),
                ("p", "Les applications de VTC ne peuvent pas prendre de passagers au terminal. Il faut marcher jusqu'à l'avenue Aviación et commander la course de là. C'est la façon la moins chère d'y aller en voiture, mais après un long vol, la nuit, ou avec plusieurs valises et des enfants, cette marche est la partie la plus pénible. Il vous faut aussi des données mobiles ou le wifi de l'aéroport pour réserver."),
                ("h2", "Location de voiture"),
                ("p", "Plusieurs loueurs ont un comptoir au terminal. Une voiture est utile si vous comptez explorer la péninsule par vous-même. Pour votre première nuit dans le centre, elle l'est moins : se garer dans les rues étroites du centre historique est difficile."),
                ("h2", "Chauffeur privé avec une pancarte à votre nom"),
                ("p", "Avec un chauffeur privé, votre transfert est organisé avant l'atterrissage. Avec Mayab Private Drivers, cela se passe ainsi :"),
                ("ol", [
                    "Envoyez-nous votre numéro de vol, l'heure d'arrivée, l'adresse et le nombre de personnes et de valises, par WhatsApp, SMS ou e-mail.",
                    "Nous confirmons par écrit un tarif fixe par véhicule. Le parking de l'aéroport est déjà inclus : rien n'est ajouté à la fin.",
                    "Un acompte de 50 % par paiement en ligne par carte (lien Stripe) confirme votre réservation. Le reste se paie le jour même, en espèces ou par carte sur le terminal dans la voiture.",
                    "Votre chauffeur vous attend dans le hall des arrivées avec une pancarte à votre nom, vous aide avec les bagages et vous accompagne jusqu'à une voiture climatisée pour 4 passagers maximum.",
                ]),
                ("p", "Votre chauffeur est interprète certifié anglais–espagnol, ce qui aide quand on arrive avec des questions sur sa nouvelle ville."),
                ("photos",),
                ("h2", "Conseils si vous vous installez à Mérida"),
                ("ul", [
                    "<strong>Beaucoup de bagages :</strong> dites-nous combien de valises et de cartons vous apportez. Nous vous dirons si tout rentre ou s'il faut un deuxième véhicule.",
                    "<strong>Si vous habitez au nord ou sur la côte :</strong> Temozón, Conkal, Cholul, Santa Fe ou Progreso sont plus loin. Un tarif convenu à l'avance évite les surprises.",
                    "<strong>Animaux :</strong> nous transportons aussi les animaux de compagnie. Demandez-le en réservant.",
                    "<strong>Votre vol de départ :</strong> réservez aussi le trajet retour vers l'aéroport et suivez les conseils de votre compagnie sur l'heure d'arrivée.",
                ]),
            ],
        },
        "it": {
            "title": "Trasporto dall'aeroporto di Mérida: guida per expat e viaggiatori",
            "short": "Guida al trasporto dall'aeroporto di Mérida",
            "desc": "Come andare dall'aeroporto internazionale di Mérida (MID) al centro o alla tua nuova casa: taxi ufficiale, autobus Va y Ven dell'aeroporto, Uber e DiDi, auto a noleggio e autista privato. Aggiornato a dicembre 2026.",
            "lede": "Le tue opzioni per uscire dall'aeroporto di Mérida, quanto costa ognuna e il dettaglio che sorprende quasi tutti i nuovi arrivati.",
            "wa": "Ciao, vorrei prenotare un transfer dall'aeroporto con Mayab Private Drivers. Il mio volo è: ",
            "ctaTitle": "Arrivi presto a Mérida?",
            "ctaText": "Mandaci il numero del volo, l'indirizzo e quante persone e valigie arrivano. Ti rispondiamo con una tariffa fissa, di solito in pochi minuti.",
            "ctaWa": "Prenota su WhatsApp", "ctaQuote": "Vedi le nostre tariffe per quartiere",
            "body": [
                ("p", "L'aeroporto internazionale di Mérida (MID) si trova a circa 8 km a sud del centro storico, a 20-30 minuti di auto. Uscirne è facile quando conosci le opzioni. Il dettaglio che sorprende quasi tutti i nuovi arrivati: Uber, DiDi e InDrive non possono prenderti davanti al terminal. Ecco come funziona ogni opzione alla fine del 2026, raccontato da un autista bilingue locale che fa questo tragitto spesso."),
                ("box", "In breve", [
                    "<strong>Taxi ufficiale dell'aeroporto:</strong> si paga in anticipo a uno sportello negli arrivi, con prezzo per zona.",
                    "<strong>Autobus Va y Ven dell'aeroporto:</strong> autobus elettrico per il centro, 45 MXN a persona.",
                    "<strong>Uber, DiDi o InDrive:</strong> il più economico in auto, ma cammini con i bagagli fino all'avenida Aviación.",
                    "<strong>Autista privato:</strong> qualcuno ti aspetta agli arrivi con il tuo nome, a una tariffa fissa concordata prima.",
                ]),
                ("h2", "Taxi ufficiale dell'aeroporto"),
                ("p", "Dopo il ritiro bagagli, cerca lo sportello dei taxi autorizzati (<em>Transporte Terrestre</em>) nella sala arrivi. Indichi la destinazione, paghi allo sportello e consegni il biglietto all'autista fuori. Le tariffe dipendono dalla zona. Il quotidiano locale Por Esto ha scritto a marzo 2026 che una corsa verso il centro costa fino a 300 MXN a persona, e che il prezzo sale con la distanza e il numero di passeggeri. Prendi il taxi solo tramite lo sportello, non da chi ti avvicina dentro il terminal."),
                ("h2", "Autobus Va y Ven dell'aeroporto"),
                ("p", "Dal 14 aprile 2026 una linea Va y Ven dedicata, con autobus elettrici Ie-Tram, collega l'aeroporto al centro: Plaza Grande, il parco di Santa Ana, il Gran Parque La Plancha e il Centro congressi, tra le altre fermate. Costa 45 MXN a persona e si paga con carta bancaria, carta Va y Ven o biglietto QR dall'app Va y Ven. È l'opzione più economica e va bene se viaggi leggero e alloggi in centro. Controlla gli orari nell'app se atterri di notte."),
                ("h2", "Uber, DiDi e InDrive"),
                ("p", "Le app di trasporto non possono caricare passeggeri al terminal. Devi camminare fino all'avenida Aviación e chiedere la corsa da lì. È il modo più economico per andare in auto, ma dopo un volo lungo, di notte, o con diverse valigie e bambini, quella camminata è la parte più faticosa. Servono anche dati mobili o il wifi dell'aeroporto per prenotare."),
                ("h2", "Auto a noleggio"),
                ("p", "Diverse compagnie di noleggio hanno un banco al terminal. L'auto conviene se pensi di esplorare la penisola da solo. Per la prima notte in centro serve meno, perché parcheggiare nelle strade strette del centro storico è difficile."),
                ("h2", "Autista privato con un cartello con il tuo nome"),
                ("p", "Con un autista privato, il tuo transfer è pronto prima di atterrare. Con Mayab Private Drivers funziona così:"),
                ("ol", [
                    "Mandaci numero del volo, orario di arrivo, indirizzo e quante persone e valigie arrivano, via WhatsApp, SMS o e-mail.",
                    "Ti confermiamo per iscritto una tariffa fissa per veicolo. Il parcheggio dell'aeroporto è già incluso, quindi alla fine non si aggiunge nulla.",
                    "Un acconto del 50% con pagamento online con carta (link Stripe) conferma la prenotazione. Il resto lo paghi il giorno stesso, in contanti o con carta sul terminale in auto.",
                    "Il tuo autista ti aspetta nell'area arrivi con un cartello con il tuo nome, ti aiuta con i bagagli e ti accompagna a un'auto con aria condizionata per massimo 4 passeggeri.",
                ]),
                ("p", "Il tuo autista è interprete certificato inglese–spagnolo, una cosa utile quando arrivi con domande sulla tua nuova città."),
                ("photos",),
                ("h2", "Consigli se ti trasferisci a Mérida"),
                ("ul", [
                    "<strong>Tanti bagagli:</strong> dicci quante valigie e scatole porti. Ti diciamo se entra tutto o se serve un secondo veicolo.",
                    "<strong>Se vivi a nord o sulla costa:</strong> Temozón, Conkal, Cholul, Santa Fe o Progreso sono più lontani. Una tariffa concordata prima evita sorprese.",
                    "<strong>Animali:</strong> trasportiamo anche animali domestici. Chiedicelo quando prenoti.",
                    "<strong>Il volo di ritorno:</strong> prenota anche il viaggio verso l'aeroporto e segui i consigli della tua compagnia aerea su quanto prima arrivare.",
                ]),
            ],
        },
    },
    {
        "slug": "living-in-merida-without-a-car",
        "date": "2026-12-26",
        "checked": "2026-12-26",
        "ctaAlt": "/tours/progreso/",
        "photos": [
            ("/assets/tours/progreso/progreso-playa-palapas.webp", {
                "en": "Beach with palapas on the shore of Progreso",
                "es": "Playa con palapas en la orilla de Progreso",
                "fr": "Plage avec des palapas sur le rivage de Progreso",
                "it": "Spiaggia con palapas sulla riva di Progreso",
            }),
            ("/assets/fleet/kia-niro-flota-trasera.webp", {
                "en": "White Kia Niro of Mayab Private Drivers, rear view",
                "es": "Kia Niro blanco de Mayab Private Drivers, vista trasera",
                "fr": "Kia Niro blanc de Mayab Private Drivers, vue arrière",
                "it": "Kia Niro bianca di Mayab Private Drivers, vista posteriore",
            }),
        ],
        "sources": [
            ("Posta, 2 Jan 2026", "https://www.posta.com.mx/yucatan/precios-de-transporte-publico-en-yucatan-en-2026/vl2145611"),
            ("Posta, 27 May 2026", "https://www.posta.com.mx/yucatan/donde-conseguir-la-tarjeta-para-va-y-ven-en-merida/vl2208899"),
            ("Posta, 25 Jul 2026", "https://www.posta.com.mx/yucatan/cuanto-cuesta-ir-a-progreso-en-autobus-precios-y-descuentos/vl2236157"),
            ("Por Esto, 4 Dec 2025", "https://www.poresto.com/yucatan/merida/2025/12/4/guia-de-movilidad-para-turistas-asi-funcionan-el-va-y-ven-taxis-y-autobuses-en-merida-y-municipios.html"),
        ],
        "en": {
            "title": "Living in Mérida Without a Car: How to Get Around Your First Months",
            "short": "Living in Mérida without a car",
            "desc": "How to get around Mérida without your own car: Va y Ven buses and fares, Uber, DiDi and taxis, the bus to Progreso beach, and when a private driver by the hour makes sense. Updated December 2026.",
            "lede": "Many people who move to Mérida wait a few months before buying a car. Here is how to get around in the meantime.",
            "wa": "Hi, I'd like to ask about an hourly driver with Mayab Private Drivers. I need help with: ",
            "ctaTitle": "Need a driver for moving-in errands?",
            "ctaText": "Tell us what you need to get done, where and for how long. We reply with a price agreed in advance, usually within minutes.",
            "ctaWa": "Ask on WhatsApp", "ctaQuote": "Or see our Progreso day trip",
            "body": [
                ("p", "Many people who move to Mérida wait a few months before buying or importing a car. They first want to know which neighborhood they'll live in, how far the supermarket is and whether they really need one. The good news is that you can get around well without a car while you decide. Here is what each option costs and how it works at the end of 2026, from a local bilingual driver."),
                ("box", "The short version", [
                    "<strong>Va y Ven buses:</strong> $12 MXN per trip, air-conditioned, paid by card or phone.",
                    "<strong>Uber, DiDi and InDrive:</strong> widely used, about $35 to $70 MXN for a short ride.",
                    "<strong>Taxis:</strong> hail them at stands and agree the fare before you get in.",
                    "<strong>Bus to Progreso:</strong> $28 MXN from the Centro, every 15 minutes.",
                    "<strong>Private driver by the hour:</strong> for the big errands of setting up a home.",
                ]),
                ("h2", "Va y Ven, the city bus system"),
                ("p", "Va y Ven is Mérida's modern bus network, with air-conditioned units on the main corridors. In 2026 the general fare is $12 MXN, the first transfer costs $6 and the next two are free within 120 minutes. Night routes cost $15 MXN. You can pay by tapping a contactless bank card or your phone (without the transfer discount), with a QR ticket from the Va y Ven app, or with the Va y Ven card. The card costs $30 MXN at the Va y Ven offices (Calle 39 near Avenida Reforma), Mercado San Benito, Plaza Fiesta or Gran Plaza, and you can top it up at OXXO, Super Akí and kiosks in the Centro. If you'll ride often, the card pays off fast because of the transfer discount."),
                ("h2", "Uber, DiDi and InDrive"),
                ("p", "Ride-hailing apps work all over the city and are the easiest choice for evenings or trips across town. Por Esto estimated a short ride at about $35 to $70 MXN, more at peak hours, in the rain or when demand is high. You can pay in cash or by card in the app. Download the apps and set up payment before you arrive."),
                ("h2", "Taxis"),
                ("p", "You'll find taxis at stands in the Centro, near hotels and at shopping malls. Agree on the fare before you get in. A short ride inside the Centro was about $40 to $80 MXN according to the same Por Esto guide."),
                ("h2", "Getting to the beach in Progreso"),
                ("p", "The Autoprogreso terminal is on Calle 62 between 65 and 67, near the Plaza Grande. Buses leave every 15 minutes from 6 am to 10 pm, cost $28 MXN one way and take 40 to 50 minutes. Expect lines on weekends and holidays."),
                ("photos",),
                ("h2", "When a private driver makes sense"),
                ("p", "Buses and apps cover daily life. The first weeks are different: that's when you buy furniture and appliances, stock up at big stores, visit houses in different neighborhoods before you sign a lease, go to medical or paperwork appointments, or receive visitors at the airport. For those days, Mayab Private Drivers offers an hourly driver: one car and one bilingual driver who waits while you go in, helps load the bags and takes you to the next stop. You agree the price in advance, with no meter and no surge."),
                ("h2", "Tips for your first months"),
                ("ul", [
                    "<strong>Choose your neighborhood with transport in mind:</strong> before signing a lease, check in the Va y Ven app which routes pass nearby.",
                    "<strong>Avoid walking at midday:</strong> the heat is strong most of the year, so plan walks and errands for the morning or evening.",
                    "<strong>Keep small bills:</strong> they're useful for taxis and small shops, even though most apps and many stores take cards.",
                ]),
            ],
        },
        "es": {
            "title": "Vivir en Mérida: cómo moverte sin coche propio los primeros meses",
            "short": "Vivir en Mérida sin coche",
            "desc": "Cómo moverte en Mérida sin coche propio: camiones Va y Ven y sus tarifas, Uber, DiDi y taxis, el camión a la playa de Progreso y cuándo conviene un chofer por hora. Actualizado a diciembre de 2026.",
            "lede": "Mucha gente que se muda a Mérida espera unos meses antes de comprar coche. Así puedes moverte mientras tanto.",
            "wa": "Hola, quiero preguntar por un chofer por hora con Mayab Private Drivers. Necesito ayuda con: ",
            "ctaTitle": "¿Necesitas chofer para los pendientes de la mudanza?",
            "ctaText": "Cuéntanos qué necesitas hacer, dónde y por cuánto tiempo. Te respondemos con un precio acordado de antemano, normalmente en minutos.",
            "ctaWa": "Preguntar por WhatsApp", "ctaQuote": "O mira nuestro paseo a Progreso",
            "body": [
                ("p", "Mucha gente que se muda a Mérida espera unos meses antes de comprar o importar un coche. Primero quiere saber en qué colonia va a vivir, qué tan lejos queda el súper y si de verdad lo necesita. La buena noticia es que puedes moverte bien sin coche mientras decides. Esto cuesta cada opción y así funciona a finales de 2026, contado por un chofer bilingüe local."),
                ("box", "En pocas palabras", [
                    "<strong>Camiones Va y Ven:</strong> $12 MXN por viaje, con aire acondicionado, pagas con tarjeta o con el celular.",
                    "<strong>Uber, DiDi e InDrive:</strong> muy usados, unos $35 a $70 MXN por un viaje corto.",
                    "<strong>Taxis:</strong> en los sitios de taxis, y acuerdas la tarifa antes de subir.",
                    "<strong>Camión a Progreso:</strong> $28 MXN desde el Centro, cada 15 minutos.",
                    "<strong>Chofer privado por hora:</strong> para los pendientes grandes de instalarte en tu casa.",
                ]),
                ("h2", "Va y Ven, el sistema de camiones de la ciudad"),
                ("p", "Va y Ven es la red moderna de camiones de Mérida, con unidades con aire acondicionado en los corredores principales. En 2026 la tarifa general es de $12 MXN, el primer transbordo cuesta $6 y los dos siguientes son gratis dentro de 120 minutos. Las rutas nocturnas cuestan $15 MXN. Puedes pagar acercando una tarjeta bancaria sin contacto o tu celular (sin el descuento de transbordo), con un boleto QR desde la app Va y Ven, o con la tarjeta Va y Ven. La tarjeta cuesta $30 MXN en las oficinas de Va y Ven (calle 39 cerca de la avenida Reforma), el Mercado San Benito, Plaza Fiesta o Gran Plaza, y la recargas en OXXO, Super Akí y cajeros del Centro. Si vas a usarlo seguido, la tarjeta se paga sola por el descuento en los transbordos."),
                ("h2", "Uber, DiDi e InDrive"),
                ("p", "Las apps de transporte funcionan en toda la ciudad y son lo más práctico de noche o para cruzar la ciudad. Por Esto calculó un viaje corto en unos $35 a $70 MXN, más en horas pico, con lluvia o cuando hay mucha demanda. Puedes pagar en efectivo o con tarjeta en la app. Descarga las apps y configura el pago antes de llegar."),
                ("h2", "Taxis"),
                ("p", "Encuentras taxis en los sitios del Centro, cerca de los hoteles y en las plazas comerciales. Acuerda la tarifa antes de subir. Un viaje corto dentro del Centro costaba unos $40 a $80 MXN según la misma guía de Por Esto."),
                ("h2", "Cómo ir a la playa en Progreso"),
                ("p", "La terminal de Autoprogreso está en la calle 62 entre 65 y 67, cerca de la Plaza Grande. Los camiones salen cada 15 minutos de 6 de la mañana a 10 de la noche, cuestan $28 MXN de ida y tardan de 40 a 50 minutos. Espera filas los fines de semana y días festivos."),
                ("photos",),
                ("h2", "Cuándo conviene un chofer privado"),
                ("p", "Los camiones y las apps resuelven el día a día. Las primeras semanas son distintas: es cuando compras muebles y electrodomésticos, haces la compra grande en tiendas de mayoreo, visitas casas en distintas colonias antes de firmar un contrato, vas a citas médicas o trámites, o recibes visitas en el aeropuerto. Para esos días, Mayab Private Drivers ofrece chofer por hora: un auto y un chofer bilingüe que te espera mientras entras, te ayuda a cargar las bolsas y te lleva a la siguiente parada. Acuerdas el precio de antemano, sin taxímetro y sin tarifa dinámica."),
                ("h2", "Consejos para tus primeros meses"),
                ("ul", [
                    "<strong>Elige tu colonia pensando en el transporte:</strong> antes de firmar un contrato, revisa en la app Va y Ven qué rutas pasan cerca.",
                    "<strong>Evita caminar al mediodía:</strong> el calor es fuerte casi todo el año, así que planea caminatas y pendientes en la mañana o en la tarde.",
                    "<strong>Ten billetes chicos:</strong> sirven para taxis y tienditas, aunque casi todas las apps y muchas tiendas aceptan tarjeta.",
                ]),
            ],
        },
        "fr": {
            "title": "Vivre à Mérida sans voiture : se déplacer les premiers mois",
            "short": "Vivre à Mérida sans voiture",
            "desc": "Comment se déplacer à Mérida sans voiture : bus Va y Ven et leurs tarifs, Uber, DiDi et taxis, le bus pour la plage de Progreso et quand un chauffeur privé à l'heure est utile. Mis à jour en décembre 2026.",
            "lede": "Beaucoup de personnes qui s'installent à Mérida attendent quelques mois avant d'acheter une voiture. Voici comment se déplacer en attendant.",
            "wa": "Bonjour, je voudrais des informations sur un chauffeur à l'heure avec Mayab Private Drivers. J'ai besoin d'aide pour : ",
            "ctaTitle": "Besoin d'un chauffeur pour les courses de l'installation ?",
            "ctaText": "Dites-nous ce que vous devez faire, où et pour combien de temps. Nous vous répondons avec un prix convenu à l'avance, en général en quelques minutes.",
            "ctaWa": "Demander sur WhatsApp", "ctaQuote": "Ou découvrez notre excursion à Progreso",
            "body": [
                ("p", "Beaucoup de personnes qui s'installent à Mérida attendent quelques mois avant d'acheter ou d'importer une voiture. Elles veulent d'abord savoir dans quel quartier elles vont vivre, à quelle distance est le supermarché et si elles en ont vraiment besoin. Bonne nouvelle : on se déplace bien sans voiture le temps de décider. Voici ce que coûte chaque option et comment elle fonctionne fin 2026, racontés par un chauffeur bilingue local."),
                ("box", "En bref", [
                    "<strong>Bus Va y Ven :</strong> 12 MXN le trajet, climatisés, paiement par carte ou téléphone.",
                    "<strong>Uber, DiDi et InDrive :</strong> très utilisés, environ 35 à 70 MXN pour un court trajet.",
                    "<strong>Taxis :</strong> aux stations de taxis, en fixant le prix avant de monter.",
                    "<strong>Bus pour Progreso :</strong> 28 MXN depuis le centre, toutes les 15 minutes.",
                    "<strong>Chauffeur privé à l'heure :</strong> pour les grosses courses de l'installation.",
                ]),
                ("h2", "Va y Ven, le réseau de bus de la ville"),
                ("p", "Va y Ven est le réseau de bus moderne de Mérida, avec des véhicules climatisés sur les grands axes. En 2026, le tarif général est de 12 MXN, la première correspondance coûte 6 MXN et les deux suivantes sont gratuites pendant 120 minutes. Les lignes de nuit coûtent 15 MXN. Vous pouvez payer en approchant une carte bancaire sans contact ou votre téléphone (sans la réduction de correspondance), avec un billet QR depuis l'application Va y Ven, ou avec la carte Va y Ven. La carte coûte 30 MXN aux bureaux de Va y Ven (calle 39 près de l'avenida Reforma), au Mercado San Benito, à Plaza Fiesta ou à Gran Plaza, et se recharge chez OXXO, Super Akí et aux bornes du centre. Si vous prenez le bus souvent, la carte est vite rentabilisée grâce à la réduction sur les correspondances."),
                ("h2", "Uber, DiDi et InDrive"),
                ("p", "Les applications de VTC fonctionnent dans toute la ville et sont le plus pratique le soir ou pour traverser la ville. Por Esto estimait un court trajet à environ 35 à 70 MXN, davantage aux heures de pointe, sous la pluie ou en cas de forte demande. Vous pouvez payer en espèces ou par carte dans l'application. Téléchargez les applications et configurez le paiement avant d'arriver."),
                ("h2", "Taxis"),
                ("p", "Vous trouverez des taxis aux stations du centre, près des hôtels et dans les centres commerciaux. Fixez le prix avant de monter. Un court trajet dans le centre coûtait environ 40 à 80 MXN selon le même guide de Por Esto."),
                ("h2", "Aller à la plage de Progreso"),
                ("p", "Le terminal d'Autoprogreso se trouve calle 62 entre 65 et 67, près de la Plaza Grande. Les bus partent toutes les 15 minutes de 6 h à 22 h, coûtent 28 MXN l'aller et mettent 40 à 50 minutes. Prévoyez de la file d'attente le week-end et les jours fériés."),
                ("photos",),
                ("h2", "Quand un chauffeur privé est utile"),
                ("p", "Les bus et les applications suffisent au quotidien. Les premières semaines sont différentes : c'est le moment d'acheter meubles et électroménager, de faire de grosses courses en magasin de gros, de visiter des logements dans plusieurs quartiers avant de signer un bail, d'aller à des rendez-vous médicaux ou administratifs, ou d'accueillir de la visite à l'aéroport. Pour ces journées, Mayab Private Drivers propose un chauffeur à l'heure : une voiture et un chauffeur bilingue qui vous attend pendant que vous entrez, vous aide à charger les sacs et vous conduit à l'arrêt suivant. Le prix est convenu à l'avance, sans compteur ni tarif dynamique."),
                ("h2", "Conseils pour vos premiers mois"),
                ("ul", [
                    "<strong>Choisissez votre quartier en pensant au transport :</strong> avant de signer un bail, vérifiez dans l'application Va y Ven quelles lignes passent à proximité.",
                    "<strong>Évitez de marcher à midi :</strong> la chaleur est forte presque toute l'année, prévoyez marches et courses le matin ou en fin de journée.",
                    "<strong>Gardez des petites coupures :</strong> utiles pour les taxis et les petits commerces, même si la plupart des applications et beaucoup de magasins acceptent la carte.",
                ]),
            ],
        },
        "it": {
            "title": "Vivere a Mérida senza auto: come spostarsi nei primi mesi",
            "short": "Vivere a Mérida senza auto",
            "desc": "Come spostarsi a Mérida senza auto: autobus Va y Ven e tariffe, Uber, DiDi e taxi, l'autobus per la spiaggia di Progreso e quando conviene un autista privato a ore. Aggiornato a dicembre 2026.",
            "lede": "Molte persone che si trasferiscono a Mérida aspettano qualche mese prima di comprare un'auto. Ecco come spostarsi nel frattempo.",
            "wa": "Ciao, vorrei informazioni su un autista a ore con Mayab Private Drivers. Mi serve aiuto per: ",
            "ctaTitle": "Ti serve un autista per le commissioni del trasloco?",
            "ctaText": "Dicci cosa devi fare, dove e per quanto tempo. Ti rispondiamo con un prezzo concordato prima, di solito in pochi minuti.",
            "ctaWa": "Chiedi su WhatsApp", "ctaQuote": "Oppure guarda la nostra gita a Progreso",
            "body": [
                ("p", "Molte persone che si trasferiscono a Mérida aspettano qualche mese prima di comprare o importare un'auto. Prima vogliono sapere in quale quartiere vivranno, quanto è lontano il supermercato e se ne hanno davvero bisogno. La buona notizia è che ci si sposta bene senza auto mentre si decide. Ecco quanto costa ogni opzione e come funziona alla fine del 2026, raccontato da un autista bilingue locale."),
                ("box", "In breve", [
                    "<strong>Autobus Va y Ven:</strong> 12 MXN a corsa, con aria condizionata, paghi con carta o telefono.",
                    "<strong>Uber, DiDi e InDrive:</strong> molto usati, circa 35-70 MXN per una corsa breve.",
                    "<strong>Taxi:</strong> ai posteggi, concordando il prezzo prima di salire.",
                    "<strong>Autobus per Progreso:</strong> 28 MXN dal centro, ogni 15 minuti.",
                    "<strong>Autista privato a ore:</strong> per le grandi commissioni del trasloco.",
                ]),
                ("h2", "Va y Ven, la rete di autobus della città"),
                ("p", "Va y Ven è la rete moderna di autobus di Mérida, con mezzi climatizzati sulle linee principali. Nel 2026 la tariffa normale è di 12 MXN, il primo cambio costa 6 MXN e i due successivi sono gratis entro 120 minuti. Le linee notturne costano 15 MXN. Puoi pagare avvicinando una carta bancaria contactless o il telefono (senza lo sconto sui cambi), con un biglietto QR dall'app Va y Ven, oppure con la tessera Va y Ven. La tessera costa 30 MXN negli uffici Va y Ven (calle 39 vicino all'avenida Reforma), al Mercado San Benito, a Plaza Fiesta o a Gran Plaza, e si ricarica da OXXO, Super Akí e ai chioschi del centro. Se la usi spesso, la tessera si ripaga presto grazie allo sconto sui cambi."),
                ("h2", "Uber, DiDi e InDrive"),
                ("p", "Le app di trasporto funzionano in tutta la città e sono la scelta più comoda la sera o per attraversare la città. Por Esto stimava una corsa breve in circa 35-70 MXN, di più nelle ore di punta, con la pioggia o quando la domanda è alta. Puoi pagare in contanti o con carta nell'app. Scarica le app e imposta il pagamento prima di arrivare."),
                ("h2", "Taxi"),
                ("p", "Trovi i taxi ai posteggi del centro, vicino agli hotel e nei centri commerciali. Concorda il prezzo prima di salire. Una corsa breve in centro costava circa 40-80 MXN secondo la stessa guida di Por Esto."),
                ("h2", "Andare al mare a Progreso"),
                ("p", "Il terminal di Autoprogreso è in calle 62 tra la 65 e la 67, vicino alla Plaza Grande. Gli autobus partono ogni 15 minuti dalle 6 alle 22, costano 28 MXN a tratta e impiegano 40-50 minuti. Nei fine settimana e nei giorni festivi aspettati la coda."),
                ("photos",),
                ("h2", "Quando conviene un autista privato"),
                ("p", "Autobus e app bastano per la vita di tutti i giorni. Le prime settimane sono diverse: è quando compri mobili ed elettrodomestici, fai la spesa grossa nei magazzini, visiti case in quartieri diversi prima di firmare un contratto, vai a visite mediche o pratiche, o accogli ospiti all'aeroporto. Per quei giorni Mayab Private Drivers offre un autista a ore: un'auto e un autista bilingue che ti aspetta mentre entri, ti aiuta a caricare le borse e ti porta alla tappa successiva. Il prezzo si concorda prima, senza tassametro e senza tariffa dinamica."),
                ("h2", "Consigli per i primi mesi"),
                ("ul", [
                    "<strong>Scegli il quartiere pensando ai trasporti:</strong> prima di firmare un contratto, controlla nell'app Va y Ven quali linee passano vicino.",
                    "<strong>Evita di camminare a mezzogiorno:</strong> il caldo è forte quasi tutto l'anno, quindi programma passeggiate e commissioni al mattino o la sera.",
                    "<strong>Tieni banconote piccole:</strong> servono per taxi e piccoli negozi, anche se quasi tutte le app e molti negozi accettano la carta.",
                ]),
            ],
        },
    },
    {
        "slug": "we-cater-to-expats",
        "date": "2026-12-26",
        "checked": "2026-12-26",
        "photos": FLEET_PHOTOS,
        "sources": [
            ("Posta, 2026", "https://www.posta.com.mx/mexico/cuantos-estadounidenses-viven-en-yucatan/vl1751066"),
        ],
        "en": {
            "title": "We Cater to Expats: Why a Bilingual Driver Is Different From an App",
            "short": "Why we cater to expats",
            "desc": "Why Mayab Private Drivers is built around Mérida's expat community: a certified English-Spanish interpreter behind the wheel, flat fares agreed in writing, and help with the errands a move actually involves. Updated December 2026.",
            "lede": "More than 11,000 Americans and Canadians now call Mérida home. Here's what a bilingual driver can take off your plate that a rideshare app can't.",
            "wa": "Hi, I'm an expat in Mérida (or moving here) and I'd like to ask about a recurring driver with Mayab Private Drivers. I need help with: ",
            "ctaTitle": "Settling in, or hosting visitors?",
            "ctaText": "Tell us what's on your list this week — an appointment, an airport pickup, a day of errands — and we reply with a flat fare, usually within minutes.",
            "ctaWa": "Ask on WhatsApp", "ctaQuote": "See our fares by neighborhood",
            "body": [
                ("p", "Mayab Private Drivers exists because of a very specific gap. Mérida has one of Mexico's largest foreign communities — a news report by Posta estimated in 2026 that more than 11,000 Americans and Canadians consider Mérida their permanent home, and the number keeps growing. Most of them arrive speaking little or no Spanish, right when they most need to deal with a bank, a government office or a doctor. That gap, not sightseeing, is why this business exists: the driver is also a certified English–Spanish interpreter, and every fare is a flat rate agreed in writing before you get in, in a language you understand."),
                ("box", "The short version", [
                    "<strong>Every trip in English or Spanish:</strong> your driver is a certified interpreter, not just bilingual.",
                    "<strong>Flat fares, agreed in writing:</strong> no app, no surge pricing, no haggling in a language that isn't yours.",
                    "<strong>Built for errands, not only sightseeing:</strong> banks, INM appointments, clinics, notaries, house-hunting.",
                    "<strong>For the whole move:</strong> from your first airport pickup to the friends and family who fly in to see your new home.",
                ]),
                ("h2", "You're not doing this alone"),
                ("p", "If you're reading this from your first week in Mérida, it can feel like you're improvising everything: which bank will open an account without a local address yet, where the closest clinic is, how INM appointments actually work. You're not improvising alone. Mérida's expat community is large enough that most of these questions have known answers — a doctor who speaks English, a notary used to foreign buyers, a bank branch that's seen your paperwork before. A local driver who works with this community every week tends to know which ones, and can get you there instead of just explaining it."),
                ("h2", "What a certified interpreter adds that a translation app can't"),
                ("p", "Ride-hailing apps solve getting from A to B. They don't solve what happens when you arrive: a receptionist who doesn't speak English, a form entirely in Spanish, a doctor explaining a diagnosis you need to understand correctly the first time. Your driver's background as a certified English–Spanish interpreter — the same skill used in medical interpretation for limited-English patients — means he can step in at the counter, not just at the curb. That matters most exactly when the stakes are highest: a medical appointment, an immigration office, a bank dispute."),
                ("h2", "The errands a move actually involves"),
                ("p", "Most of what fills an expat's first months in Mérida isn't a tourist itinerary. It's a list like this:"),
                ("ul", [
                    "<strong>Banking:</strong> opening an account, sorting out a wire transfer, a branch visit that needs more than Google Translate.",
                    "<strong>INM (immigration):</strong> your residency appointment, a renewal, or picking up a resolved document, on a date and time that doesn't move.",
                    "<strong>Medical and dental:</strong> a first visit to a new doctor, lab work, a specialist referral — with someone who can make sure nothing gets lost in translation.",
                    "<strong>Notary and legal paperwork:</strong> signing for a property, a power of attorney, or any document where precision matters.",
                    "<strong>House-hunting:</strong> visiting several neighborhoods and properties in one day before you commit to a lease or a purchase.",
                    "<strong>SAT and utilities:</strong> getting a tax ID, setting up CFE (electricity) or water service for a new address.",
                ]),
                ("photos",),
                ("h2", "Not just for newcomers"),
                ("p", "Even expats who've lived in Mérida for years keep using a private driver for the days that don't fit a bus schedule: parents or friends flying in who don't speak Spanish, a full day of specialist appointments, or simply a night out where you'd rather not worry about a ride home. For those days, see our guides on <a href=\"/blog/merida-airport-transportation/\">getting from Mérida airport</a> and on <a href=\"/blog/living-in-merida-without-a-car/\">getting around your first months without a car</a>."),
                ("h2", "Before your first appointment"),
                ("ul", [
                    "<strong>Bring your paperwork:</strong> passport, INM card or FMM, and any letters or forms you've already received — it helps to show your driver what the appointment is about.",
                    "<strong>Tell us the address, not just the neighborhood:</strong> many offices and clinics share a street with several similarly named buildings.",
                    "<strong>Book a little early:</strong> arriving ahead of a government appointment gives you a buffer if the line is long.",
                    "<strong>Ask if you're unsure:</strong> if you don't know what a letter from INM or SAT means, send us a photo of it when you book — we'll tell you what to expect.",
                ]),
            ],
        },
        "es": {
            "title": "Atendemos a los expats: por qué un chofer bilingüe es distinto a una app",
            "short": "Por qué atendemos a los expats",
            "desc": "Por qué Mayab Private Drivers está pensado para la comunidad de expats de Mérida: un intérprete certificado inglés-español al volante, tarifas fijas acordadas por escrito, y ayuda con los trámites que trae una mudanza. Actualizado a diciembre de 2026.",
            "lede": "Más de 11,000 estadounidenses y canadienses ya viven en Mérida. Esto es lo que un chofer bilingüe te resuelve y una app de transporte no.",
            "wa": "Hola, soy expat en Mérida (o me voy a mudar) y quiero preguntar por un chofer recurrente con Mayab Private Drivers. Necesito ayuda con: ",
            "ctaTitle": "¿Instalándote, o recibiendo visitas?",
            "ctaText": "Cuéntanos qué tienes pendiente esta semana — una cita, recoger a alguien en el aeropuerto, un día de trámites — y te respondemos con una tarifa fija, normalmente en minutos.",
            "ctaWa": "Preguntar por WhatsApp", "ctaQuote": "Ver nuestras tarifas por colonia",
            "body": [
                ("p", "Mayab Private Drivers existe por un vacío muy concreto. Mérida tiene una de las comunidades extranjeras más grandes de México — un reportaje de Posta calculó en 2026 que más de 11,000 estadounidenses y canadienses consideran a Mérida su hogar permanente, y la cifra sigue creciendo. La mayoría llega hablando poco o nada de español, justo cuando más lo necesita: en un banco, una oficina de gobierno o con un médico. Ese vacío, no el turismo, es la razón de este negocio: el chofer es también intérprete certificado inglés-español, y cada viaje es una tarifa fija acordada por escrito antes de subir, en un idioma que entiendes."),
                ("box", "En pocas palabras", [
                    "<strong>Cada viaje en inglés o español:</strong> tu chofer es intérprete certificado, no solo bilingüe.",
                    "<strong>Tarifas fijas, acordadas por escrito:</strong> sin app, sin tarifa dinámica, sin regatear en un idioma que no es el tuyo.",
                    "<strong>Pensado para trámites, no solo paseos:</strong> bancos, citas en INM, clínicas, notarías, búsqueda de casa.",
                    "<strong>Para toda la mudanza:</strong> desde tu primer traslado del aeropuerto hasta las visitas que llegan a conocer tu nueva casa.",
                ]),
                ("h2", "No eres el único haciendo esto"),
                ("p", "Si lees esto en tu primera semana en Mérida, puede sentirse como que estás improvisando todo: qué banco te abre cuenta sin domicilio comprobable todavía, dónde queda la clínica más cercana, cómo funcionan en realidad las citas de INM. No improvisas solo. La comunidad de expats en Mérida es lo bastante grande como para que la mayoría de estas preguntas ya tengan respuesta conocida — un médico que habla inglés, una notaría acostumbrada a compradores extranjeros, una sucursal que ya ha visto tus papeles antes. Un chofer local que trabaja con esta comunidad cada semana suele saber cuáles son, y puede llevarte en vez de solo explicártelo."),
                ("h2", "Lo que aporta un intérprete certificado que una app de traducción no"),
                ("p", "Las apps de transporte resuelven llegar de un punto a otro. No resuelven lo que pasa al llegar: una recepcionista que no habla inglés, un formulario completo en español, un médico explicando un diagnóstico que necesitas entender bien a la primera. El chofer tiene formación como intérprete certificado inglés-español — la misma que se usa en interpretación médica para pacientes con inglés limitado — y eso significa que puede acompañarte en el mostrador, no solo dejarte en la puerta. Eso importa justo cuando más se juega: una cita médica, una oficina de migración, una aclaración bancaria."),
                ("h2", "Los trámites que trae en realidad una mudanza"),
                ("p", "La mayor parte de lo que llena los primeros meses de un expat en Mérida no es un itinerario turístico. Es una lista como esta:"),
                ("ul", [
                    "<strong>Bancos:</strong> abrir una cuenta, resolver una transferencia, una visita a sucursal que necesita más que Google Translate.",
                    "<strong>INM (migración):</strong> tu cita de residencia, una renovación, o recoger un trámite resuelto, en una fecha y hora que no se mueve.",
                    "<strong>Médico y dental:</strong> una primera visita con un médico nuevo, estudios de laboratorio, una referencia a especialista — con alguien que se asegure de que nada se pierde en la traducción.",
                    "<strong>Notaría y trámites legales:</strong> firmar por una propiedad, un poder notarial, o cualquier documento donde la precisión importa.",
                    "<strong>Búsqueda de casa:</strong> visitar varias colonias y propiedades en un día antes de comprometerte a un contrato o una compra.",
                    "<strong>SAT y servicios:</strong> sacar tu RFC, dar de alta CFE (luz) o el agua para una dirección nueva.",
                ]),
                ("photos",),
                ("h2", "No solo para los recién llegados"),
                ("p", "Hasta los expats que llevan años en Mérida siguen usando un chofer privado para los días que no caben en un horario de camión: padres o amigos que llegan sin hablar español, un día completo de citas con especialistas, o simplemente una salida nocturna donde prefieres no preocuparte por el regreso. Para esos días, mira nuestras guías sobre <a href=\"/es/blog/merida-airport-transportation/\">llegar del aeropuerto de Mérida</a> y sobre <a href=\"/es/blog/living-in-merida-without-a-car/\">moverte tus primeros meses sin coche</a>."),
                ("h2", "Antes de tu primera cita"),
                ("ul", [
                    "<strong>Trae tus papeles:</strong> pasaporte, tarjeta de INM o FMM, y cualquier carta o formulario que ya hayas recibido — ayuda mostrarle al chofer de qué trata la cita.",
                    "<strong>Danos la dirección, no solo la colonia:</strong> muchas oficinas y clínicas comparten calle con varios edificios de nombre parecido.",
                    "<strong>Reserva con un poco de anticipación:</strong> llegar antes de una cita de gobierno te da margen si la fila está larga.",
                    "<strong>Pregunta si tienes dudas:</strong> si no sabes qué significa una carta de INM o del SAT, mándanos una foto al reservar — te decimos qué esperar.",
                ]),
            ],
        },
        "fr": {
            "title": "Nous servons les expatriés : pourquoi un chauffeur bilingue vaut mieux qu'une appli",
            "short": "Pourquoi nous servons les expatriés",
            "desc": "Pourquoi Mayab Private Drivers est pensé pour la communauté d'expatriés de Mérida : un interprète certifié anglais-espagnol au volant, des tarifs fixes convenus par écrit, et de l'aide pour les démarches d'une installation. Mis à jour en décembre 2026.",
            "lede": "Plus de 11 000 Américains et Canadiens vivent désormais à Mérida. Voici ce qu'un chauffeur bilingue vous règle qu'une appli de VTC ne peut pas faire.",
            "wa": "Bonjour, je suis expatrié à Mérida (ou je m'installe bientôt) et je voudrais des informations sur un chauffeur régulier avec Mayab Private Drivers. J'ai besoin d'aide pour : ",
            "ctaTitle": "Installation en cours, ou visite de proches ?",
            "ctaText": "Dites-nous ce que vous avez à faire cette semaine — un rendez-vous, un passager à récupérer à l'aéroport, une journée de démarches — et nous vous répondons avec un tarif fixe, en général en quelques minutes.",
            "ctaWa": "Demander sur WhatsApp", "ctaQuote": "Voir nos tarifs par quartier",
            "body": [
                ("p", "Mayab Private Drivers existe à cause d'un manque très concret. Mérida a l'une des plus grandes communautés étrangères du Mexique — un article de Posta estimait en 2026 que plus de 11 000 Américains et Canadiens considèrent Mérida comme leur domicile permanent, et le nombre continue de croître. La plupart arrivent en parlant peu ou pas espagnol, précisément quand ils en ont le plus besoin : dans une banque, un bureau administratif ou chez un médecin. Ce manque, pas le tourisme, explique l'existence de cette entreprise : le chauffeur est aussi interprète certifié anglais-espagnol, et chaque course est un tarif fixe convenu par écrit avant de monter, dans une langue que vous comprenez."),
                ("box", "En bref", [
                    "<strong>Chaque course en anglais ou en espagnol :</strong> votre chauffeur est interprète certifié, pas seulement bilingue.",
                    "<strong>Tarifs fixes, convenus par écrit :</strong> pas d'appli, pas de tarif dynamique, pas de négociation dans une langue qui n'est pas la vôtre.",
                    "<strong>Pensé pour les démarches, pas seulement les visites :</strong> banques, rendez-vous à l'INM, cliniques, notaires, recherche de logement.",
                    "<strong>Pour toute l'installation :</strong> de votre premier transfert depuis l'aéroport aux proches qui viennent découvrir votre nouveau logement.",
                ]),
                ("h2", "Vous n'êtes pas seul à vivre cela"),
                ("p", "Si vous lisez ceci pendant votre première semaine à Mérida, tout peut sembler improvisé : quelle banque ouvre un compte sans justificatif de domicile local, où se trouve la clinique la plus proche, comment fonctionnent vraiment les rendez-vous à l'INM. Vous n'improvisez pas seul. La communauté d'expatriés de Mérida est assez grande pour que la plupart de ces questions aient déjà une réponse connue — un médecin qui parle anglais, un notaire habitué aux acheteurs étrangers, une agence bancaire qui a déjà vu vos papiers. Un chauffeur local qui travaille chaque semaine avec cette communauté sait en général lesquels, et peut vous y conduire plutôt que simplement vous l'expliquer."),
                ("h2", "Ce qu'apporte un interprète certifié qu'une appli de traduction ne peut pas"),
                ("p", "Les applications de VTC résolvent le trajet d'un point A à un point B. Elles ne résolvent pas ce qui se passe à l'arrivée : une réceptionniste qui ne parle pas anglais, un formulaire entièrement en espagnol, un médecin qui explique un diagnostic que vous devez comprendre correctement du premier coup. La formation de votre chauffeur comme interprète certifié anglais-espagnol — la même utilisée en interprétation médicale pour les patients à anglais limité — signifie qu'il peut intervenir au guichet, pas seulement sur le trottoir. Cela compte le plus précisément quand l'enjeu est le plus élevé : un rendez-vous médical, un bureau d'immigration, un litige bancaire."),
                ("h2", "Les démarches qu'implique vraiment une installation"),
                ("p", "Ce qui remplit les premiers mois d'un expatrié à Mérida n'est pas un itinéraire touristique. C'est une liste comme celle-ci :"),
                ("ul", [
                    "<strong>Banque :</strong> ouvrir un compte, régler un virement, une visite d'agence qui demande plus que Google Traduction.",
                    "<strong>INM (immigration) :</strong> votre rendez-vous de résidence, un renouvellement, ou récupérer un dossier traité, à une date et une heure qui ne bougent pas.",
                    "<strong>Médecin et dentiste :</strong> une première visite chez un nouveau médecin, des analyses, une orientation vers un spécialiste — avec quelqu'un qui s'assure que rien ne se perd dans la traduction.",
                    "<strong>Notaire et démarches juridiques :</strong> signer pour un bien, une procuration, ou tout document où la précision compte.",
                    "<strong>Recherche de logement :</strong> visiter plusieurs quartiers et biens en une journée avant de s'engager sur un bail ou un achat.",
                    "<strong>SAT et services :</strong> obtenir un numéro fiscal, ouvrir le compteur CFE (électricité) ou l'eau pour une nouvelle adresse.",
                ]),
                ("photos",),
                ("h2", "Pas seulement pour les nouveaux arrivants"),
                ("p", "Même les expatriés installés à Mérida depuis des années continuent d'utiliser un chauffeur privé pour les journées qui ne tiennent pas dans un horaire de bus : des parents ou amis qui arrivent sans parler espagnol, une journée entière de rendez-vous chez des spécialistes, ou simplement une soirée où l'on préfère ne pas se soucier du retour. Pour ces journées, consultez nos guides sur <a href=\"/fr/blog/merida-airport-transportation/\">quitter l'aéroport de Mérida</a> et sur <a href=\"/fr/blog/living-in-merida-without-a-car/\">se déplacer sans voiture les premiers mois</a>."),
                ("h2", "Avant votre premier rendez-vous"),
                ("ul", [
                    "<strong>Apportez vos papiers :</strong> passeport, carte INM ou FMM, et toute lettre ou formulaire déjà reçu — cela aide votre chauffeur à comprendre l'objet du rendez-vous.",
                    "<strong>Donnez-nous l'adresse, pas seulement le quartier :</strong> de nombreux bureaux et cliniques partagent une rue avec plusieurs bâtiments au nom similaire.",
                    "<strong>Réservez un peu en avance :</strong> arriver avant un rendez-vous administratif vous laisse une marge si la file est longue.",
                    "<strong>N'hésitez pas à demander :</strong> si vous ne comprenez pas une lettre de l'INM ou du SAT, envoyez-nous une photo en réservant — nous vous dirons à quoi vous attendre.",
                ]),
            ],
        },
        "it": {
            "title": "Siamo pensati per gli expat: perché un autista bilingue batte un'app",
            "short": "Perché siamo pensati per gli expat",
            "desc": "Perché Mayab Private Drivers è pensato per la comunità di expat di Mérida: un interprete certificato inglese-spagnolo al volante, tariffe fisse concordate per iscritto, e aiuto con le pratiche di un trasferimento. Aggiornato a dicembre 2026.",
            "lede": "Più di 11.000 americani e canadesi vivono ormai a Mérida. Ecco cosa ti risolve un autista bilingue che un'app di trasporto non può fare.",
            "wa": "Ciao, sono un expat a Mérida (o sto per trasferirmi) e vorrei informazioni su un autista ricorrente con Mayab Private Drivers. Mi serve aiuto per: ",
            "ctaTitle": "Ti stai sistemando, o ricevi visite?",
            "ctaText": "Dicci cosa hai in programma questa settimana — un appuntamento, un arrivo in aeroporto, una giornata di commissioni — e ti rispondiamo con una tariffa fissa, di solito in pochi minuti.",
            "ctaWa": "Chiedi su WhatsApp", "ctaQuote": "Vedi le nostre tariffe per quartiere",
            "body": [
                ("p", "Mayab Private Drivers esiste per colmare un vuoto molto concreto. Mérida ha una delle comunità straniere più grandi del Messico — un articolo di Posta ha stimato nel 2026 che più di 11.000 americani e canadesi considerano Mérida la propria casa permanente, e il numero continua a crescere. La maggior parte arriva parlando poco o niente spagnolo, proprio quando ne ha più bisogno: in banca, in un ufficio pubblico o dal medico. Questo vuoto, non il turismo, è il motivo per cui esiste questa attività: l'autista è anche interprete certificato inglese-spagnolo, e ogni corsa ha una tariffa fissa concordata per iscritto prima di salire, in una lingua che capisci."),
                ("box", "In breve", [
                    "<strong>Ogni corsa in inglese o spagnolo:</strong> il tuo autista è interprete certificato, non solo bilingue.",
                    "<strong>Tariffe fisse, concordate per iscritto:</strong> niente app, niente tariffa dinamica, niente contrattazioni in una lingua che non è la tua.",
                    "<strong>Pensato per le pratiche, non solo per le gite:</strong> banche, appuntamenti INM, cliniche, notai, ricerca casa.",
                    "<strong>Per tutto il trasferimento:</strong> dal primo transfer dall'aeroporto alle visite di amici e parenti che vengono a vedere la tua nuova casa.",
                ]),
                ("h2", "Non sei l'unico a farlo"),
                ("p", "Se leggi questo nella tua prima settimana a Mérida, può sembrare che stai improvvisando tutto: quale banca apre un conto senza ancora un indirizzo locale comprovato, dove si trova la clinica più vicina, come funzionano davvero gli appuntamenti INM. Non improvvisi da solo. La comunità di expat a Mérida è abbastanza grande perché la maggior parte di queste domande abbia già una risposta nota — un medico che parla inglese, un notaio abituato ad acquirenti stranieri, una filiale che ha già visto le tue carte. Un autista locale che lavora ogni settimana con questa comunità di solito sa quali sono, e può portartici invece di limitarsi a spiegartelo."),
                ("h2", "Quello che offre un interprete certificato che un'app di traduzione non può"),
                ("p", "Le app di trasporto risolvono lo spostamento da un punto A a un punto B. Non risolvono quello che succede all'arrivo: una receptionist che non parla inglese, un modulo interamente in spagnolo, un medico che spiega una diagnosi che devi capire bene la prima volta. La formazione del tuo autista come interprete certificato inglese-spagnolo — la stessa usata nell'interpretariato medico per pazienti con inglese limitato — significa che può affiancarti allo sportello, non solo lasciarti all'ingresso. Questo conta soprattutto quando la posta in gioco è più alta: un appuntamento medico, un ufficio immigrazione, una controversia bancaria."),
                ("h2", "Le pratiche che comporta davvero un trasferimento"),
                ("p", "Gran parte di ciò che riempie i primi mesi di un expat a Mérida non è un itinerario turistico. È una lista come questa:"),
                ("ul", [
                    "<strong>Banca:</strong> aprire un conto, sistemare un bonifico, una visita in filiale che richiede più di Google Traduttore.",
                    "<strong>INM (immigrazione):</strong> il tuo appuntamento per la residenza, un rinnovo, o il ritiro di una pratica conclusa, in una data e un'ora che non si spostano.",
                    "<strong>Medico e dentista:</strong> una prima visita da un nuovo medico, esami di laboratorio, una visita specialistica — con qualcuno che si assicura che nulla si perda nella traduzione.",
                    "<strong>Notaio e pratiche legali:</strong> firmare per una proprietà, una procura, o qualsiasi documento dove la precisione conta.",
                    "<strong>Ricerca casa:</strong> visitare diversi quartieri e immobili in un giorno prima di impegnarti in un contratto o un acquisto.",
                    "<strong>SAT e utenze:</strong> ottenere il codice fiscale, attivare la CFE (elettricità) o l'acqua per un nuovo indirizzo.",
                ]),
                ("photos",),
                ("h2", "Non solo per i nuovi arrivati"),
                ("p", "Anche gli expat che vivono a Mérida da anni continuano a usare un autista privato per le giornate che non rientrano in un orario di autobus: genitori o amici in arrivo che non parlano spagnolo, una giornata intera di visite specialistiche, o semplicemente una serata in cui preferisci non pensare al rientro. Per quei giorni, guarda le nostre guide su <a href=\"/it/blog/merida-airport-transportation/\">come uscire dall'aeroporto di Mérida</a> e su <a href=\"/it/blog/living-in-merida-without-a-car/\">come spostarti nei primi mesi senza auto</a>."),
                ("h2", "Prima del tuo primo appuntamento"),
                ("ul", [
                    "<strong>Porta i tuoi documenti:</strong> passaporto, carta INM o FMM, e qualsiasi lettera o modulo già ricevuto — aiuta mostrare all'autista di cosa tratta l'appuntamento.",
                    "<strong>Dacci l'indirizzo, non solo il quartiere:</strong> molti uffici e cliniche condividono la via con più edifici dal nome simile.",
                    "<strong>Prenota con un po' di anticipo:</strong> arrivare prima di un appuntamento governativo ti dà margine se la fila è lunga.",
                    "<strong>Chiedi se hai dubbi:</strong> se non sai cosa significhi una lettera dell'INM o del SAT, mandacene una foto quando prenoti — ti diciamo cosa aspettarti.",
                ]),
            ],
        },
    },
]

STYLE = """<style>
:root{
  --cream:#FBF3E6; --cream-soft:#F2E3CB; --ink:#15323A; --ink-soft:#52676B;
  --petrol:#0E5950; --petrol-deep:#0B413B; --terracotta:#D2652E; --terracotta-strong:#B84F22;
  --line:rgba(21,50,58,0.14); --white:#FFFFFF;
}
*{box-sizing:border-box}
body{margin:0;font-family:'Inter',system-ui,sans-serif;background:var(--cream);color:var(--ink)}
h1,h2,h3{font-family:'Baloo 2',system-ui,sans-serif}
a{text-decoration:none}
.wrap{max-width:780px;margin:0 auto;padding:0 20px}
.post p,.post li{color:var(--ink-soft);font-size:17px;line-height:1.75}
.post p{margin:0 0 18px}
.post h2{font-size:26px;color:var(--petrol-deep);margin:34px 0 10px}
.post ol,.post ul{margin:0 0 18px;padding-left:24px}
.post li{margin-bottom:8px}
.post strong{color:var(--ink)}
.post a{color:var(--petrol);font-weight:600;text-decoration:underline}
.box{background:var(--white);border:1px solid var(--line);border-radius:16px;padding:20px 24px;margin:26px 0}
.box h2{font-size:19px !important;margin:0 0 10px !important}
.box ul{margin:0;padding-left:20px}
.photos{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:26px 0}
.photos img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:16px;box-shadow:0 2px 10px rgba(21,50,58,0.12)}
.lang a{display:inline-block;padding:9px 12px;border-radius:999px;font-weight:700;font-size:13px;color:var(--ink)}
.lang a.on{background:var(--petrol);color:var(--white)}
.btn{display:inline-block;background:var(--terracotta-strong);color:var(--white) !important;font-weight:700;font-size:17px;padding:14px 26px;border-radius:999px;text-decoration:none !important}
.cta{background:var(--petrol-deep);border-radius:18px;padding:26px;margin:40px 0 20px;text-align:center}
.cta h2{color:var(--white) !important;margin:0 0 8px !important}
.cta p{color:rgba(255,255,255,0.85) !important}
.cta .alt{display:inline-block;margin-top:14px;color:var(--white) !important;font-weight:600}
.sources{font-size:14px !important;line-height:1.6 !important}
.card{display:block;background:var(--white);border:1px solid var(--line);border-radius:16px;padding:22px 24px;margin:0 0 18px}
.card h2{font-size:22px;color:var(--petrol-deep);margin:0 0 6px}
.card p{margin:0 0 8px;color:var(--ink-soft);font-size:16px;line-height:1.6}
@media (max-width:640px){
  .photos{grid-template-columns:1fr}
  .nav-links{order:3;width:100%;gap:16px !important;flex-wrap:wrap}
  .nav-links a{font-size:15.5px !important;padding:6px 0}
  .wa-btn-text{display:none}
}
</style>"""

WA_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 1 1-3.8-7.1"></path><path d="M21 3l-6 6"></path><path d="M8 10h.01M12 10h.01M16 10h.01"></path></svg>'


def wa_link(text):
    return f"https://wa.me/{WA}?text=" + urllib.parse.quote(text, safe="")


def esc(s):
    return html.escape(s, quote=True)


def head(lang, title, desc, path, alternates, og_type):
    u = UI[lang]
    alt = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE}{alternates[l]}">' for l in LANGS
    ) + f'\n<link rel="alternate" hreflang="x-default" href="{SITE}{alternates["en"]}">'
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)} | Mayab Private Drivers</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{path}">
{alt}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Mayab Private Drivers">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:locale" content="{u['locale']}">
<meta property="og:image" content="{SITE}/assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;600;700;800&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
{STYLE}
<script>window.va = window.va || function () {{ (window.vaq = window.vaq || []).push(arguments); }};</script>
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>"""


def header(lang, alternates):
    u = UI[lang]
    p = prefix(lang)
    on = ' class="on" aria-current="page"'
    switch = "".join(
        f'<a href="{alternates[l]}" hreflang="{l}"{on if l == lang else ""}>{l.upper()}</a>'
        for l in LANGS
    )
    return f"""
<header style="position:sticky;top:0;z-index:40;background:rgba(251,243,230,0.94);backdrop-filter:blur(6px);border-bottom:1px solid var(--line)">
  <div style="max-width:1180px;margin:0 auto;padding:12px 20px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
    <a href="{p}/" style="display:flex;align-items:center;gap:10px">
      <img src="/assets/logo-car-icon.png" alt="Mayab Private Drivers" width="185" height="34" style="height:34px;width:185px;display:block">
      <span style="line-height:1.05">
        <span style="display:block;font-family:'Baloo 2';font-weight:800;font-size:22px;color:var(--terracotta)">Mayab</span>
        <span style="display:block;font-family:'Baloo 2';font-weight:700;font-size:21px;color:var(--petrol);letter-spacing:.06em">PRIVATE DRIVERS</span>
      </span>
    </a>
    <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap">
      <nav class="nav-links" style="display:flex;align-items:center;gap:18px">
        <a href="{p}/" style="font-weight:600;font-size:16.5px;color:var(--ink)">{u['home']}</a>
        <a href="{p}/#servicios" style="font-weight:600;font-size:16.5px;color:var(--ink)">{u['services']}</a>
        <a href="{p}/#testimonios" style="font-weight:600;font-size:16.5px;color:var(--ink)">{u['reviews']}</a>
        <a href="{p}/blog/" style="font-weight:600;font-size:16.5px;color:var(--ink)">{u['blog']}</a>
      </nav>
      <div class="lang" role="group" aria-label="Idioma / Language" style="display:flex;gap:6px;background:var(--cream-soft);padding:4px;border-radius:999px">{switch}</div>
      <a href="{wa_link(u['waGeneral'])}" target="_blank" rel="noopener" aria-label="WhatsApp" style="display:inline-flex;align-items:center;gap:8px;background:var(--terracotta-strong);color:var(--white);font-weight:700;font-size:16.5px;padding:10px 18px;border-radius:999px;white-space:nowrap">{WA_SVG}<span class="wa-btn-text">WhatsApp</span></a>
    </div>
  </div>
</header>"""


def footer(lang):
    return f'\n<footer style="padding:30px 20px;text-align:center;color:var(--ink-soft);font-size:16px">© 2026 Mayab Private Drivers — {UI[lang]["rights"]}</footer>'


def jsonld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + "\n</script>"


def render_body(lang, post, t):
    out = []
    for block in t["body"]:
        kind = block[0]
        if kind == "p":
            out.append(f"<p>{block[1]}</p>")
        elif kind == "h2":
            out.append(f"<h2>{esc(block[1])}</h2>")
        elif kind in ("ul", "ol"):
            out.append(f"<{kind}>" + "".join(f"<li>{li}</li>" for li in block[1]) + f"</{kind}>")
        elif kind == "box":
            out.append('<div class="box"><h2>' + esc(block[1]) + "</h2><ul>" + "".join(f"<li>{li}</li>" for li in block[2]) + "</ul></div>")
        elif kind == "photos":
            imgs = "".join(
                f'<img src="{src}" alt="{esc(alts[lang])}" loading="lazy" width="800" height="600">'
                for src, alts in post["photos"]
            )
            out.append(f'<div class="photos">{imgs}</div>')
    return "\n".join(out)


def build_post(post, lang):
    t = post[lang]
    u = UI[lang]
    p = prefix(lang)
    path = f"{p}/blog/{post['slug']}/"
    alternates = {l: f"{prefix(l)}/blog/{post['slug']}/" for l in LANGS}
    pub = fmt_date(lang, post["date"])
    chk = fmt_date(lang, post["checked"])
    alt_href = (p + post["ctaAlt"]) if post.get("ctaAlt") else "/cotiza/"
    sources = " · ".join(f'<a href="{url}" target="_blank" rel="noopener nofollow">{esc(name)}</a>' for name, url in post["sources"])
    parts = [head(lang, t["title"], t["desc"], path, alternates, "article"), header(lang, alternates)]
    parts.append(f"""
<div class="wrap" style="padding-top:18px">
  <nav aria-label="breadcrumb" style="font-size:15px;color:var(--ink-soft)">
    <a href="{p}/" style="display:inline-block;padding:8px 0;color:var(--petrol);font-weight:600;text-decoration:underline">{u['home']}</a>
    <span style="margin:0 6px">/</span>
    <a href="{p}/blog/" style="display:inline-block;padding:8px 0;color:var(--petrol);font-weight:600;text-decoration:underline">{u['blog']}</a>
    <span style="margin:0 6px">/</span>
    <span>{esc(t['short'])}</span>
  </nav>
</div>

<main class="wrap" style="padding:18px 20px 60px">
<article class="post">
  <h1 style="font-size:clamp(28px,5vw,40px);color:var(--petrol-deep);margin:10px 0 8px;line-height:1.15">{esc(t['title'])}</h1>
  <p style="font-size:19px !important;margin-bottom:10px">{esc(t['lede'])}</p>
  <p style="font-size:14px !important;margin-bottom:26px">{u['published']} <time datetime="{post['date']}">{pub}</time> · Mayab Private Drivers</p>
{render_body(lang, post, t)}
  <div class="cta">
    <h2>{esc(t['ctaTitle'])}</h2>
    <p>{esc(t['ctaText'])}</p>
    <a class="btn" href="{wa_link(t['wa'])}" target="_blank" rel="noopener">{esc(t['ctaWa'])}</a><br>
    <a class="alt" href="{alt_href}">{esc(t['ctaQuote'])} →</a>
  </div>
  <p class="sources">{u['sources']}: {sources}. {u['updated']}: {chk}.</p>
</article>
</main>""")
    parts.append(footer(lang))
    parts.append(jsonld({
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": t["title"],
        "description": t["desc"],
        "inLanguage": lang,
        "datePublished": post["date"],
        "dateModified": post["checked"],
        "mainEntityOfPage": SITE + path,
        "image": [SITE + src for src, _ in post["photos"]],
        "author": {"@type": "Organization", "name": "Mayab Private Drivers", "url": SITE + "/"},
        "publisher": {"@type": "Organization", "name": "Mayab Private Drivers", "logo": {"@type": "ImageObject", "url": SITE + "/assets/logo-car-icon.png"}},
    }))
    parts.append(jsonld({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["home"], "item": f"{SITE}{p}/"},
            {"@type": "ListItem", "position": 2, "name": u["blog"], "item": f"{SITE}{p}/blog/"},
            {"@type": "ListItem", "position": 3, "name": t["short"], "item": SITE + path},
        ],
    }))
    parts.append("</body>\n</html>\n")
    return path, "\n".join(parts)


def build_index(lang):
    u = UI[lang]
    p = prefix(lang)
    path = f"{p}/blog/"
    alternates = {l: f"{prefix(l)}/blog/" for l in LANGS}
    cards = []
    for post in sorted(POSTS, key=lambda x: x["date"], reverse=True):
        t = post[lang]
        cards.append(f"""  <a class="card" href="{p}/blog/{post['slug']}/">
    <h2>{esc(t['title'])}</h2>
    <p>{esc(t['lede'])}</p>
    <p style="font-size:14px"><time datetime="{post['date']}">{fmt_date(lang, post['date'])}</time></p>
    <span style="color:var(--petrol);font-weight:700">{u['readMore']}</span>
  </a>""")
    parts = [head(lang, u["blogTitle"], u["blogDesc"], path, alternates, "website"), header(lang, alternates)]
    parts.append(f"""
<div class="wrap" style="padding-top:18px">
  <nav aria-label="breadcrumb" style="font-size:15px;color:var(--ink-soft)">
    <a href="{p}/" style="display:inline-block;padding:8px 0;color:var(--petrol);font-weight:600;text-decoration:underline">{u['home']}</a>
    <span style="margin:0 6px">/</span>
    <span>{u['blog']}</span>
  </nav>
</div>
<main class="wrap" style="padding:18px 20px 60px">
  <h1 style="font-size:clamp(28px,5vw,40px);color:var(--petrol-deep);margin:10px 0 8px">{esc(u['blogTitle'])}</h1>
  <p style="font-size:18px;color:var(--ink-soft);margin:0 0 28px;line-height:1.6">{esc(u['blogIntro'])}</p>
{chr(10).join(cards)}
</main>""")
    parts.append(footer(lang))
    parts.append(jsonld({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": u["home"], "item": f"{SITE}{p}/"},
            {"@type": "ListItem", "position": 2, "name": u["blog"], "item": SITE + path},
        ],
    }))
    parts.append("</body>\n</html>\n")
    return path, "\n".join(parts)


def write(path, content):
    fs = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(fs), exist_ok=True)
    with open(fs, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", os.path.relpath(fs, ROOT))


if __name__ == "__main__":
    for lang in LANGS:
        write(*build_index(lang))
        for post in POSTS:
            write(*build_post(post, lang))
