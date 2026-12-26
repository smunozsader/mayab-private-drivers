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
  .nav-links{display:none !important}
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
<link rel="icon" href="/favicon.ico">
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
    sources = " · ".join(f'<a href="{url}" target="_blank" rel="noopener nofollow">{esc(name)}</a>' for name, url in post["sources"])
    parts = [head(lang, t["title"], t["desc"], path, alternates, "article"), header(lang, alternates)]
    parts.append(f"""
<div class="wrap" style="padding-top:18px">
  <nav aria-label="breadcrumb" style="font-size:14px;color:var(--ink-soft)">
    <a href="{p}/" style="color:var(--petrol);font-weight:600">{u['home']}</a>
    <span style="margin:0 6px">/</span>
    <a href="{p}/blog/" style="color:var(--petrol);font-weight:600">{u['blog']}</a>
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
    <a class="alt" href="/cotiza/">{esc(t['ctaQuote'])} →</a>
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
  <nav aria-label="breadcrumb" style="font-size:14px;color:var(--ink-soft)">
    <a href="{p}/" style="color:var(--petrol);font-weight:600">{u['home']}</a>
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
