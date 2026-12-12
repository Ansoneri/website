#!/usr/bin/env python3
"""Build the English home page (en/index.html) from the Latvian index.html.

    python3 tools/build_en.py

How it works
- TABLE below holds exact Latvian substrings of index.html and their English text. They are applied
  longest first (a stable sort by length), so a short entry never clobbers part of a longer one.
  Every entry replaces all of its occurrences. Where a short word means different things in
  different places, the entry carries its context (">Plāns<", '"Plāns"').
- If an entry is no longer found when its turn comes, the build stops with a non-zero exit and lists
  those entries: someone changed the Latvian copy, so the English needs the same change.
- Relative URLs are rewritten for the /en/ folder (assets/... -> ../assets/..., profils.html ->
  ../profils.html?lang=en). External links stay as they are.
- Afterwards the output is scanned for Latvian left in what a visitor sees or hears (text, alt,
  aria-label, title, placeholder, meta content, data-t/data-d and JS string literals). CSS and code
  comments are not scanned. Leftovers are printed with their line numbers and the exit code is 1.

Rules for the English (see CLAUDE.md): Kristers's voice, "you" and "I", short hyphens (never em
dashes), no exclamation marks, no emoji, no psychologist/therapy words, never "PhD" as a title.
"""
import html
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "index.html")
OUT = os.path.join(ROOT, "en", "index.html")

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true">'

# (Latvian exact substring, English). Order here is by page section; the build sorts by length.
TABLE = [
    # ---- head ----
    ('<html lang="lv">', '<html lang="en">'),
    ("Kristers Ansons - fitnesa un mentālās veiktspējas treneris", "Kristers Ansons - fitness and mental performance coach"),
    ("Personīgs fitnesa un mentālās veiktspējas treneris Rīgā un tiešsaistē. IRONMAN, HYROX un sporta zinātne vienā metodē. Sāc ar bezmaksas profilu.",
     "Personal fitness and mental performance coach in Riga and online. IRONMAN, HYROX and sport science in one method. Start with a free profile."),
    ('<link rel="canonical" href="https://ansoneri.com/">', '<link rel="canonical" href="https://ansoneri.com/en/">'),
    ('<meta property="og:locale" content="lv_LV">', '<meta property="og:locale" content="en_GB">\n<meta property="og:locale:alternate" content="lv_LV">'),
    ('<meta property="og:url" content="https://ansoneri.com/">', '<meta property="og:url" content="https://ansoneri.com/en/">'),

    # ---- header ----
    ('aria-label="Galvenā navigācija"', 'aria-label="Main navigation"'),
    ('aria-label="Kristers Ansons - sākums"', 'aria-label="Kristers Ansons - home"'),
    ('<a href="#elites-fitness">Veiktspēja</a>', '<a href="#elites-fitness">Performance</a>'),
    ('<a href="#tavs-profils">Profils</a>', '<a href="#tavs-profils">Profile</a>'),
    ('<a href="#pieredze">Metode</a>', '<a href="#pieredze">Method</a>'),
    ('<a href="#darbs">Sadarbība</a>', '<a href="#darbs">Process</a>'),
    ('<a href="#mentor">Piedāvājums</a>', '<a href="#mentor">Offer</a>'),
    (">Klienti<", ">Clients<"),
    ("Sākt sadarbību", "Work with me"),
    ('<a class="nav__lang" href="en/" hreflang="en" lang="en" aria-label="English">EN</a>',
     '<a class="nav__lang" href="../" hreflang="lv" lang="lv" aria-label="Latviski">LV</a>'),

    # ---- hero ----
    ('<p class="lead">Ar <span class="hl">14 gadu pieredzi</span> augstu sasniegumu sportā un <span class="hl">maģistra grādu sporta zinātnē</span>, jūtos kā grāmatu nūģis ar muskuļiem. Jau <span class="hl">30+ klienti</span> ir saņēmuši manu palīdzību savas veselības un fitnesa formas uzlabošanā.</p>',
     '<p class="lead">With <span class="hl">14 years of experience</span> in high-performance sport and a <span class="hl">master\'s degree in sport science</span>, I feel like a book nerd with muscles. <span class="hl">30+ clients</span> have already had my help improving their health and fitness.</p>'),
    ('Iepazīsti mani tuvāk<svg', 'Get to know me<svg'),
    ('<a href="par-mani.html">Par mani</a>', '<a href="par-mani.html">About me</a>'),
    ('aria-label="Vai tu lepojies ar to, kā izskaties, jūties un funkcionē?"', 'aria-label="Are you proud of how you look, feel and function?"'),
    ("Fitnesa un mentālās veiktspējas treneris", "Fitness and mental performance coach"),
    ("Vai tu lepojies<br>ar to, kā izskaties,<br>jūties un funkcionē?", "Are you proud<br>of how you look,<br>feel and function?"),
    ("Uzzini zemāk - 5 jautājumi, 1 minūte", "Find out below - 5 questions, 1 min"),

    # ---- performance map ----
    ('aria-label="Pilna veiktspēja"', 'aria-label="Full performance"'),
    ("<b>Augstākā līmeņa fitness nav tikai izskats.</b> Tas ir daudzu īpašību un rīcību kopums, kurā <b class=\"hl\">ķermenis un prāts</b> strādā tev par labu.",
     "<b>Top-level fitness is not just about looks.</b> It is a whole set of qualities and habits, where <b class=\"hl\">body and mind</b> work in your favour."),
    ("<strong>Pilna<br>veiktspēja</strong>", "<strong>Full<br>performance</strong>"),
    ("Vai tu spēj spontāni noskriet maratonu darba apavos?", "Could you run a marathon on the spot, in your work shoes?"),
    ("Izturība nenozīmē, cik labi tu funkcionē treniņā. Tā nozīmē, cik daudz enerģijas tev ir jebkurā dienas brīdī un cik daudz tu spēj paveikt.",
     "Endurance is not about how well you do in a workout. It is how much energy you have at any time of the day and how much you can get done."),
    ("<span>Pētījums</span>", "<span>Study</span>"),
    (">Izturība<", ">Endurance<"),
    ("Vai tu spēj noturēt uz pleciem savu radinieku? Vai vismaz uznest smagus maisus piektajā stāvā bez aizelšanās?", "Could you carry a family member on your shoulders? Or at least take heavy bags up to the fifth floor without getting out of breath?"),
    ("Spēks nav tikai svari zālē. Tas ir ķermenis, kas iztur slodzi, pasargā locītavas un ļauj tev justies drošam jebkurā vecumā.",
     "Strength is not just weights in the gym. It is a body that handles load, protects your joints and lets you feel capable at any age."),
    (">Spēks<", ">Strength<"),
    ("Vai tu vari apsēsties uz grīdas un piecelties bez rokām?", "Can you sit down on the floor and stand up without using your hands?"),
    ("Kustīgums, līdzsvars un koordinācija. Ķermenis, kas kustas brīvi visos virzienos un nesāp, kad pieliecies vai pagriezies.",
     "Mobility, balance and coordination. A body that moves freely in every direction and doesn't hurt when you bend or turn."),
    (">Funkcionalitāte<", ">Function<"),
    ("Vai tavs ēdiens tev dod enerģiju visai dienai, vai pusdienlaikā jau gribi gulēt?", "Does your food give you energy for the whole day, or do you want a nap by lunchtime?"),
    ("Ēdiens ir degviela, nevis vainas sajūta. Sakārtots uzturs dod stabilu enerģiju, un pietiekami olbaltumvielu ļauj treniņam pārvērsties muskuļos.",
     "Food is fuel, not guilt. Well-organised nutrition gives you steady energy, and enough protein lets your training turn into muscle."),
    (">Uzturs<", ">Nutrition<"),
    ("Vai tu spēj atjaunoties vienā dienā, lai izturētu visu nedēļu, vai esi ilgstoši noguris?", "Can you recover in a day so you last the whole week, or are you tired all the time?"),
    ("Miegs ir vieta, kur treniņš kļūst par rezultātu. Kad basketbolisti pagarināja miegu, viņu sprints un metienu precizitāte uzlabojās.",
     "Sleep is where training turns into results. When basketball players slept longer, their sprint times and shooting accuracy improved."),
    (">Atjaunošanās<", ">Recovery<"),
    ("Vai tava galva strādā tikpat labi pulksten 16 kā pulksten 9?", "Does your head work as well at 4 pm as it does at 9 am?"),
    ("Mentālā veiktspēja ir enerģija, fokuss un skaidri lēmumi visas dienas garumā. Ķermenis un prāts nav atsevišķi: kustības uzlabo arī domāšanu.",
     "Mental performance is energy, focus and clear decisions all day long. Body and mind are not separate: movement improves thinking too."),
    (">Prāts<", ">Mind<"),
    ("Vai tu lepojies ar saviem ikdienas ieradumiem, pat ja neko neesi ieplānojis?", "Are you proud of your everyday habits, even when you have planned nothing?"),
    ("Tava forma ir tavu ikdienas izvēļu summa. Cilvēki ar labu paškontroli retāk cīnās ar sevi: viņiem palīdz ieradumi, kas pareizo izvēli padara par vieglāko.",
     "Your shape is the sum of your everyday choices. People with good self-control fight themselves less: their habits make the right choice the easy one."),
    (">Ieradumi<", ">Habits<"),

    # ---- quick profile ----
    ('aria-label="Tavs profils"', 'aria-label="Your profile"'),
    ("Noskaidro savu potenciālu.", "Find out your potential."),
    ("Atbildi godīgi, un profils parādīs, <em>cik daudz veiktspējas tu vēl atstāj neizmantotas</em> un ar ko sākt.",
     "Answer honestly, and the profile will show <em>how much performance you are still leaving unused</em> and where to start."),
    ("5 jautājumi · 1 minūte · bez reģistrācijas", "5 questions · 1 minute · no sign-up"),
    ('aria-label="Ātrais profils"', 'aria-label="Quick profile"'),
    ("Cik regulārs ir tavs treniņu plāns?<small>Pēdējā mēneša laikā</small>", "How regular is your training?<small>Over the last month</small>"),
    ("<span>1 · Bez plāna</span><span>5 · Ik nedēļu pēc plāna</span>", "<span>1 · No plan</span><span>5 · Every week, to a plan</span>"),
    ("Cik stipri stress ietekmē tavu dzīvi?<small>Darbs, ģimene, nauda, viss kopā</small>", "How much does stress affect your life?<small>Work, family, money, all of it</small>"),
    ("<span>1 · Gandrīz nemaz</span><span>5 · Ļoti stipri</span>", "<span>1 · Hardly at all</span><span>5 · Very much</span>"),
    ("Cik kvalitatīvi tu guli?<small>Vai pamosties atpūties?</small>", "How well do you sleep?<small>Do you wake up rested?</small>"),
    ("<span>1 · Slikti</span><span>5 · Izcili</span>", "<span>1 · Poorly</span><span>5 · Very well</span>"),
    ("Cik motivēts tu esi trenēties?<small>Šobrīd, ne ideālajā nedēļā</small>", "How motivated are you to train?<small>Right now, not in an ideal week</small>"),
    ("<span>1 · Nav motivācijas</span><span>5 · Pilnīgi</span>", "<span>1 · No motivation</span><span>5 · Fully</span>"),
    ("Kā tu vērtē savu veselību kopumā?<small>Tava paša vērtējums</small>", "How would you rate your health overall?<small>Your own rating</small>"),
    ("<span>1 · Slikta</span><span>5 · Izcila</span>", "<span>1 · Poor</span><span>5 · Excellent</span>"),
    ("Tava ātrā atbilde", "Your quick result"),
    ("Visvairāk vari iegūt šeit", "Your biggest gain is here"),
    ("Tava stiprā puse", "Your strong side"),
    ("Gribi vairāk?", "Want more?"),
    ("Pilnais profils", "Full profile"),
    ("10 minūtes · detalizēta atskaite ar tavām prioritātēm", "10 minutes · a detailed report with your priorities"),
    ("Vēlies sakārtot šīs lietas?", "Want to sort this out?"),
    ('rel="noopener">Sazināmies</a><small>Atstāj kontaktus, es sazināšos</small>', 'rel="noopener">Let\'s talk</a><small>Leave your contacts and I will get back to you</small>'),
    ("Iegūsti pilno profilu", "Get the full profile"),
    ("Novērtē visus 5 punktus, un šeit parādīsies tavs profils.", "Rate all 5 and your profile will appear here."),
    ("Trenera atgriezeniskā saite pēc tavām atbildēm, nevis medicīnisks vai psiholoģisks novērtējums.",
     "A coach's feedback on your answers, not a medical or psychological assessment."),
    # quick profile script: the five keys are also the bar labels, so they change everywhere at once
    ('"Treniņi"', '"Training"'),
    ('"Miers"', '"Calm"'),
    ("Miers: [", "Calm: ["),
    ('"Miegs"', '"Sleep"'),
    ("Miegs: [", "Sleep: ["),
    ('"Motivācija"', '"Motivation"'),
    ('"Veselība"', '"Health"'),
    ("Plāns, kas iederas tavā nedēļā. Regulāri 3 treniņi dod vairāk nekā perfekts plāns, ko neizpildi.",
     "A plan that fits your week. 3 regular sessions give you more than a perfect plan you don't follow."),
    ("Stresa slodze. Plānam jāpielāgojas smagām nedēļām, un atjaunošanās rituāli jāieliek kalendārā.",
     "Stress load. Your plan has to adapt to hard weeks, and recovery rituals go into your calendar."),
    ("Miegs. Tas nosaka, cik daudz no treniņa ķermenis spēj pārvērst progresā. Sāc ar regulāru gulētiešanas laiku.",
     "Sleep. It decides how much of your training your body can turn into progress. Start with a regular bedtime."),
    ("Iemesls trenēties. Mērķis, kas ir tavs, un mazi, izmērāmi soļi, kas rāda progresu.",
     "A reason to train. A goal that is yours, and small, measurable steps that show progress."),
    ("Veselības pamats. Pirms slodzes kāpināšanas jāsaprot, kas tevi ierobežo.",
     "Your health comes first. Before we raise the load, we need to understand what limits you."),
    ("Regularitāte. Tu jau proti noturēt ritmu.", "Consistency. You already know how to keep a rhythm."),
    ("Stresa noturība. Tev ir rezerve slodzes kāpināšanai.", "Stress resilience. You have room to raise the load."),
    ("Miegs. Atjaunošanās pamats jau strādā.", "Sleep. The base of your recovery already works."),
    ("Motivācija. Dzinējs jau ir, vajag virzienu.", "Motivation. The drive is there, it needs a direction."),
    ("Veselība. Labs sākumpunkts progresam.", "Health. A good starting point for progress."),
    ("Vispirms veselība", "Health first"),
    ("Pirms plāna jāsaprot, kas tevi ierobežo. Novērtējums sāksies ar sarunu par veselību, un, ja vajag, ar ārsta vai fizioterapeita pārbaudi.",
     "Before the plan, we need to understand what limits you. The assessment starts with a conversation about your health and, if needed, a check with a doctor or physiotherapist."),
    ("Gatavs nākamajam līmenim", "Ready for the next level"),
    ("Pamats ir stabils. Nākamais progress nāks no testiem un precīza plāna, nevis no vairāk darba.",
     "Your base is solid. The next progress will come from testing and a precise plan, not from more work."),
    ("Augsta slodze, maza rezerve", "High load, little reserve"),
    ("Tu trenējies regulāri, bet atjaunošanās neiet līdzi. Risks ir stagnācija vai pārslodze, nevis slinkums.",
     "You train regularly, but your recovery is not keeping up. The risk is stagnation or overload, not laziness."),
    ("Motivācija bez sistēmas", "Motivation without a system"),
    ("Gribēšanas pietiek. Trūkst plāna, kas iederas nedēļā un rāda progresu.",
     "The will is there. What is missing is a plan that fits your week and shows progress."),
    ("Sistēma bez dzirksteles", "A system without a spark"),
    ("Ritms ir, bet dzinējs sāk izdegt. Vajag mērķi, kas ir tavs, un redzamu progresu.",
     "The rhythm is there, but the drive is starting to burn out. You need a goal that is yours and progress you can see."),
    ('"Restarts"', '"Restart"'),
    ("Labākais sākums ir mazs un regulārs. Pirmās 4 nedēļas būvējam ieradumu, ne rekordus.",
     "The best start is small and regular. In the first 4 weeks we build a habit, not records."),
    ("Pamats bez atjaunošanās", "A base without recovery"),
    ("Miegs ir vājākais posms. Bez tā treniņš dod mazāk, nekā varētu.",
     "Sleep is the weakest link. Without it, training gives you less than it could."),
    ("Augsta spriedze", "High tension"),
    ("Stress ēd to pašu rezervi, ko treniņš. Plānam jābūt elastīgam.",
     "Stress eats into the same reserve as training. Your plan has to be flexible."),
    ("Sistēma bez pamata", "A system without a base"),
    ("Viss pārējais ir vietā. Trūkst regulāra treniņu ritma.",
     "Everything else is in place. What is missing is a regular training rhythm."),
    ("Dzinējs gaida dzirksteli", "The engine is waiting for a spark"),
    ("Pirmais solis ir atrast iemeslu, kas ir tavs, nevis kāda cita.",
     "The first step is to find a reason that is yours, not someone else's."),
    ("Pirms slodzes kāpināšanas jāsaprot, kas tevi ierobežo.", "Before we raise the load, we need to understand what limits you."),
    ("Testi. Tie parādīs, kur ir nākamie 5 %.", "Tests. They will show where your next 5% is."),
    ("Vēl nav. Tas ir labs sākumpunkts, ne spriedums.", "Not yet. That is a good starting point, not a verdict."),

    # ---- second question ----
    ("Pro atlēta rezultāti bez pro atlēta grafika.", "Pro athlete results without a pro athlete schedule."),

    # ---- how my method came about ----
    ("Kā tapusi mana metode", "How my method was built"),
    ('alt="Kristers ar klientu āra treniņā"', 'alt="Kristers with a client at an outdoor session"'),
    ("1 reize", "1 session"),
    ('"12 ned."', '"12 weeks"'),
    ('"Gadi"', '"Years"'),
    ('"1 - Gadi"', '"1 - Years"'),

    # ---- how we work ----
    ("Kā mēs strādājam", "How we work"),
    (">Novērtējums<", ">Assessment<"),
    ('"Novērtējums"', '"Assessment"'),
    (">Plāns<", ">Plan<"),
    ('"Plāns"', '"Plan"'),
    (">Darbs kopā<", ">Working together<"),
    ('"Darbs kopā"', '"Working together"'),
    (">Pielāgošana<", ">Adjusting<"),
    ('"Pielāgošana"', '"Adjusting"'),
    ("1.-2. nedēļa", "Weeks 1-2"),
    ("1. nedēļa", "Week 1"),
    ("Katru nedēļu", "Every week"),
    ("Ik 4 nedēļas", "Every 4 weeks"),
    ("Saruna, pilnais profils un testi. Sākam ar faktiem, nevis minējumiem.",
     "A conversation, the full profile and tests. We start with facts, not guesses."),
    ("Pēc 4. soļa cikls sākas no jauna, ar jaunu mērķi.", "After step 4 the cycle starts again, with a new goal."),
    ('alt="Kristers vēro klienta testu laboratorijā"', 'alt="Kristers watching a client\'s test in the lab"'),
    ("Saruna par mērķi un tavu īsto nedēļu", "A conversation about your goal and your real week"),
    ("Spēka, izturības un ķermeņa sastāva testi", "Strength, endurance and body composition tests"),
    ("Miegs, stress un motivācija", "Sleep, stress and motivation"),
    ("Es uzbūvēju plānu, kas iederas tavā dzīvē, nevis otrādi.", "I build a plan that fits your life, not the other way round."),
    ('alt="Kristers pie darba galda sastāda klienta plānu"', 'alt="Kristers at his desk, writing a client\'s plan"'),
    ("Treniņi pa dienām", "Training day by day"),
    ("Uzturs un atjaunošanās", "Nutrition and recovery"),
    ("Mentālie rīki grūtajām dienām", "Mental tools for the hard days"),
    ("Tu dari, es esmu blakus. Ja nedēļa neiet, plāns mainās tajā pašā nedēļā.",
     "You do the work, I am right beside you. If the week does not go to plan, the plan changes that same week."),
    ("Iknedēļas atskaite, 5 minūtes", "A weekly check-in, 5 minutes"),
    ("Saziņa darba dienās", "Contact on weekdays"),
    ("Es laicīgi pamanu, kad tev nesanāk", "I notice early when things are not working"),
    ("Mērām atkārtoti, un nākamo bloku veidojam no rezultātiem.", "We measure again and build the next block from the results."),
    ('alt="Darba galds, pie kura pārskatu rezultātus un pielāgoju plānu"', 'alt="The desk where I review results and adjust the plan"'),
    ("Atkārtoti testi", "Retests"),
    ("Pārskats: kas strādā un kas tālāk", "Review: what works and what comes next"),
    ("Pārskats: kas strādā", "Review: what works"),
    ("Nākamais mērķis", "The next goal"),
    ("<h3>Novērtē</h3>", "<h3>Assess</h3>"),
    ("<h3>Plāno</h3>", "<h3>Plan</h3>"),
    ("<h3>Dari</h3>", "<h3>Do</h3>"),
    ("<h3>Pielāgo</h3>", "<h3>Adjust</h3>"),
    # the older method section (hidden on the page, kept one-to-one)
    ("Četri soļi līdz izmērāmam progresam.", "Four steps to measurable progress."),
    ("Novērtējums: saruna, analīze, testi", "Assessment: conversation, analysis, tests"),
    ("Pilnais profils un pieteikums", "The full profile and application"),
    ("Es uzbūvēju tavu plānu", "I build your plan"),
    ("Treniņi pa nedēļām un dienām", "Training week by week, day by day"),
    ("Miegs un dienas ritms", "Sleep and daily rhythm"),
    ("Mentālās veiktspējas rīki", "Mental performance tools"),
    ('alt="Kristers skrien IRONMAN Tallinn finiša taisnē"', 'alt="Kristers on the final straight at IRONMAN Tallinn"'),
    ("Tu izpildi, es mentorēju", "You do the work, I mentor"),
    ("Mentālās veiktspējas atbalsts", "Mental performance support"),
    ("Palīdzība smagās nedēļās", "Help in hard weeks"),
    ('alt="Kristers šķērso IRONMAN Tallinn finiša līniju"', 'alt="Kristers crossing the IRONMAN Tallinn finish line"'),
    ("Testējam, pārbaudām, pielāgojam", "We test, check and adjust"),
    ("Plāna korekcija tajā pašā nedēļā", "Plan changes the same week"),
    ("Kontrolpunkti ik 4 nedēļas", "Checkpoints every 4 weeks"),

    # ---- offer ----
    ("<h2 class=\"sect\">Piedāvājums</h2>", "<h2 class=\"sect\">Offer</h2>"),
    ("No pirmā soļa līdz pilnai sistēmai.", "From the first step to the full system."),
    ('aria-label="Plāns tieši tev vai mentorings"', 'aria-label="A plan made for you or mentorship"'),
    ("<h3>Plāns tieši tev</h3>", "<h3>A plan made for you</h3>"),
    ("<h3>Mentorings</h3>", "<h3>Mentorship</h3>"),
    ('<span role="columnheader">Mentorings</span>', '<span role="columnheader">Mentorship</span>'),
    ("<small>vienreiz</small>", "<small>one-off</small>"),
    ("Personalizēts plāns 2 mēnešiem. Es to izveidoju, tu seko pats.",
     "A personal plan for 2 months. I build it, you follow it yourself."),
    ("Sākuma saruna un tavs profils", "A first conversation and your profile"),
    ("Treniņu plāns un uztura vadlīnijas", "Training plan and nutrition guidelines"),
    ("Stratēģiskā konsultācija", "Strategy consultation"),
    ('<h3 class="fp-strip__t">PDF plāns</h3>', '<h3 class="fp-strip__t">PDF plan</h3>'),
    ("2 mēnešu plāns iesācējiem „Fitnesa pamati” - uzreiz e-pastā.", "A 2-month plan for beginners, „Fitnesa pamati” (in Latvian) - straight to your e-mail."),
    ("<li>Treniņi, uzturs un padomi</li>", "<li>Training, nutrition and tips</li>"),
    ("<li>Gym, kardio un funkcionālie treniņi</li>", "<li>Gym, cardio and functional training</li>"),
    ("<li>Sāc jau šodien</li>", "<li>Start today</li>"),
    (">Saņemt plānu</a>", ">Get the plan</a>"),
    ("Pasūtīt plānu", "Order the plan"),
    ("Ātrākais rezultāts", "Fastest results"),
    ('<p class="o-per">mēnesī</p>', '<p class="o-per">per month</p>'),
    ("Personīgi veidots plāns, ko realizējam kopā. Es esmu blakus katru nedēļu, un viss nepieciešamais ir iekļauts.",
     "A personally built plan that we carry out together. I am with you every week, and everything you need is included."),
    ("4 konsultācijas mēnesī", "4 consultations a month"),
    ("Plāns pielāgots katru nedēļu", "Plan adjusted every week"),
    ("Iknedēļas atskaite: es laicīgi pamanu, kad tev nesanāk", "Weekly check-in: I notice early when things are not working"),
    ("Regulāra testēšana un progresa salīdzināšana", "Regular testing and progress comparison"),
    ("Treniņu, uztura un dzīvesveida plāns", "Training, nutrition and lifestyle plan"),
    ("Vērtīgi uzziņas materiāli, kas paliek tev", "Valuable reference materials that stay with you"),
    ("Pieteikties", "Apply"),
    ("vai sāc ar bezmaksas profilu", "or start with the free profile"),
    (">Konsultācija<", ">Consultation<"),
    ("<small>stundā</small>", "<small>per hour</small>"),
    ("Viena saruna par tavu jautājumu.", "One conversation about your question."),
    ("Klātienē Rīgā vai tiešsaistē", "In person in Riga or online"),
    ("Atbildes uz taviem jautājumiem", "Answers to your questions"),
    ("Skaidrs nākamais solis", "A clear next step"),
    ("Pieteikt konsultāciju", "Book a consultation"),
    # comparison
    ("Ko izvēlēties?", "Which one to choose?"),
    ('rowheader">Cena<', 'rowheader">Price<'),
    ("<span>50 € stundā</span><span>150 € vienreiz</span><span>300 € mēnesī</span>",
     "<span>50 € per hour</span><span>150 € one-off</span><span>300 € per month</span>"),
    ("Konsultāciju skaits", "Consultations"),
    ("<span>1 sākumā</span><span>4 mēnesī</span>", "<span>1 at the start</span><span>4 a month</span>"),
    ("Ko saņem", "What you get"),
    ("Atbildes un nākamo soli", "Answers and the next step"),
    ("Treniņu plānu un uztura vadlīnijas", "A training plan and nutrition guidelines"),
    ("Plānu, uzturu, atjaunošanos un visus materiālus", "Plan, nutrition, recovery and all materials"),
    ("Kad dzīve mainās", "When life changes"),
    ("Jauna konsultācija", "A new consultation"),
    ("Plāns jāveido no jauna", "The plan has to be made again"),
    ("Pielāgoju tajā pašā nedēļā", "I adjust it the same week"),
    ("Kas pamana, ja nesanāk", "Who notices when things slip"),
    ("<span>Tu pats</span><span>Tu pats</span><span>Es</span>", "<span>You</span><span>You</span><span>Me</span>"),
    ("Progresa mērījumi", "Progress measurements"),
    ("<span>Sākumā</span><span>Regulāri</span>", "<span>At the start</span><span>Regularly</span>"),
    ('rowheader">Der, ja<', 'rowheader">Right for you if<'),
    ("Ir viens konkrēts jautājums", "You have one specific question"),
    ("Proti noturēt ritmu pats", "You can keep the rhythm yourself"),
    ("Gribi treneri blakus un plānu, kas mainās līdz ar tevi", "You want a coach beside you and a plan that changes with you"),
    ("Pētījumā tie, kas trenējās ar treneri blakus, kāpināja slodzi ātrāk un ieguva vairāk spēka nekā tie, kas to pašu programmu pildīja paši (",
     "In a study, people who trained with a coach beside them raised their load faster and gained more strength than those who did the same programme on their own ("),
    ("Mazzetti u.c., 2000", "Mazzetti et al., 2000"),

    # ---- third question ----
    ("Cik tālu tu esi no savas labākās formas?", "How far are you from your best shape?"),
    ('<span class="qa">Cik tālu tu esi</span>', '<span class="qa">How far are you</span>'),
    ('<span class="qb">no savas labākās formas?</span>', '<span class="qb">from your best shape?</span>'),

    # ---- closing ----
    ("Tavs fitness ir tavu pēdējo 1000 izvēļu summa.", "Your fitness is the sum of your last 1000 choices."),
    ("Sākt pieteikumu", "Start your application"),
    ("Profils bez maksas · konsultācija 50 €", "The profile is free · consultation 50 €"),
    ("Spēks un daile, neuzvarams prāts.", "Strength and beauty, an unbeatable mind."),
    ("Apdomā, ko vēlies sasniegt, un piesakies uz konsultāciju. Par nākamajiem soļiem izrunāsim tālāk.",
     "Think about what you want to achieve and book a consultation. We will talk through the next steps from there."),
    # ---- phone menu (5 Dec 2026) ----
    ("en?'Menu':'Izvēlne'", "en?'Menu':'Menu'"),
    ("en?'Close menu':'Aizvērt izvēlni'", "en?'Close menu':'Close menu'"),
    # ---- round 3 (5 Dec 2026) ----
    ('<p class="lead"><span class="hl">Elites fiziskās un psiholoģiskās sagatavotības treneris, hibrīdatlēts un sporta zinātnieks.</span> Cauri eksperimentiem un teorijām uz pasaules līmeņa fitnesa koučingu.</p>',
     '<p class="lead"><span class="hl">Coach of elite physical and psychological preparation, hybrid athlete and sport scientist.</span> Through experiments and theory to world-class fitness coaching.</p>'),
    ('Mans koučings sākas nevis ar gatavu plānu, bet ar <span class="hl">individuālu interviju</span> par tavu pagātni, traumām un mērķiem. Tāpēc katra sadarbība ietver šos <span class="hl">4 soļus</span>, kas atkārtojas, līdz sasniedz savu ideālo formu un jūties pilnībā patstāvīgs turpināt bez manas palīdzības.',
     'My coaching does not start with a ready-made plan but with an <span class="hl">individual interview</span> about your past, injuries and goals. That is why every collaboration includes these <span class="hl">4 steps</span>, repeated until you reach your ideal shape and feel fully able to carry on without my help.'),
    ('Ar katru klientu vienojamies par precīzu pieeju - cik bieži tiekamies, kā sazināmies un ko mērām. Pieeja ir individuāla, bet sistēma, kas to vada, ir viena.',
     'With every client we agree on the exact approach - how often we meet, how we keep in touch and what we measure. The approach is individual, the system behind it is one.'),
    ('alt="Kristers RSU pētījumu laboratorijā"','alt="Kristers in the RSU research lab"'),
    ('alt="Kristers ar klientiem sporta zālē"','alt="Kristers with clients in the gym"'),
    ('alt="Konsultāciju stūris Kristera studijā"','alt="The consultation corner in Kristers\'s studio"'),
    ('Neesi gatavs tik daudz investēt?','Not ready to invest that much?'),
    # ---- how we work: the four steps from Par mani (5 Dec 2026) ----
    ("Pirmā saruna, pilnais profils un testi. Noskaidroju tavus mērķus, ierobežojumus un to, kā izskatās tava īstā nedēļa - darbs, ģimene, miegs un stress.",
     "The first conversation, the full profile and tests. I find out your goals, your limits and what your real week looks like - work, family, sleep and stress."),
    ('alt="Kristers sarunā ar klientu pie galda"', 'alt="Kristers talking with a client at a table"'),
    ("<span>Saruna par mērķi un tavu pagātni</span>", "<span>A conversation about your goal and your past</span>"),
    ("<span>Pilnais profils un testi</span>", "<span>The full profile and tests</span>"),
    ("<span>Tava īstā nedēļa: darbs, miegs, stress</span>", "<span>Your real week: work, sleep, stress</span>"),
    ("<h3>Konteksts</h3>", "<h3>Context</h3>"),
    ("<h3>Plānošana</h3>", "<h3>Planning</h3>"),
    ("Plāns, kas iederas tavā dzīvē: treniņi pa dienām, uzturs, atjaunošanās un mentālie rīki. Slodze atbilst tavam līmenim, laikam un mērķim.",
     "A plan that fits your life: training by day, nutrition, recovery and mental tools. The load matches your level, your time and your goal."),
    ('alt="Kristers pie datora sastāda klienta plānu"', 'alt="Kristers at the computer building a client plan"'),
    ("<h3>Mentorings un pieskatīšana</h3>", "<h3>Mentoring and follow-up</h3>"),
    ("Iknedēļas atskaite, saziņa un atbalsts - gan fiziski, gan mentāli. Ja nedēļa neiet, plāns mainās tajā pašā nedēļā.",
     "A weekly check-in, contact and support - physically and mentally. If a week is not working, the plan changes the same week."),
    ("<span>Iknedēļas atskaite</span>", "<span>Weekly check-in</span>"),
    ("<span>Saziņa un atbalsts darba dienās</span>", "<span>Contact and support on weekdays</span>"),
    ("<h3>Pielāgošana un testēšana</h3>", "<h3>Adjusting and testing</h3>"),
    ("Ik pēc 4 nedēļām atkārtoti testi un pārskats - kas strādā, kas jāmaina un kāds ir nākamais mērķis.",
     "Every 4 weeks, repeat tests and a review - what works, what needs to change and what the next goal is."),
    ("<span>Pārskats: kas strādā, kas jāmaina</span>", "<span>Review: what works, what needs to change</span>"),
    # ---- how my method came about (version A, 5 Dec 2026) ----
    ("Viss, ko esmu iemācījies, tagad ir sistēmā, ko veidoju tev.", "Everything I have learned is now a system I build for you."),
    ('<span class="va__y">Zinātne</span>', '<span class="va__y">Science</span>'),
    ('<span class="va__y">Šodien</span>', '<span class="va__y">Today</span>'),
    ('<span class="va__t">Riteņbraukšana</span>', '<span class="va__t">Cycling</span>'),
    ('<span class="va__t">MSc un RSU</span>', '<span class="va__t">MSc and RSU</span>'),
    ('<span class="va__t">30+ klienti</span>', '<span class="va__t">30+ clients</span>'),
    ("6 profesionālās sezonas Itālijā, Igaunijā un Francijā. Vairāki pjedestāli Latvijas čempionātos elites grupā.", "6 professional seasons in Italy, Estonia and France. Several elite podiums at the Latvian championships."),
    ("No izturības uz spēku, muskuļiem un funkcionalitāti - ar tiem pašiem principiem.", "From endurance to strength, muscle and function - on the same principles."),
    ("HYROX Pro 1:12 Rīgā. IRONMAN 10:50 Tallinā - 2 stundas ātrāk par plānoto.", "HYROX Pro 1:12 in Riga. IRONMAN 10:50 in Tallinn - 2 hours faster than planned."),
    ("Sporta zinātnes maģistrs, RSU jaunais pētnieks, ceļā uz doktorantūru.", "Master of sport science, junior researcher at RSU, on the way to a doctorate."),
    ("Rīgā, Indijā un Nīderlandē. Viss iepriekšējais - vienā sistēmā tev.", "In Riga, India and the Netherlands. Everything above - in one system for you."),
    ('alt="Kristers uz Latvijas čempionāta pjedestāla 2024"', 'alt="Kristers on the Latvian championship podium, 2024"'),
    ('alt="Kristers pēc riteņbraukšanas karjeras"', 'alt="Kristers after his cycling career"'),
    ('alt="Kristers IRONMAN Tallinn finišā"', 'alt="Kristers at the IRONMAN Tallinn finish"'),
    ("Uzzini par mani vairāk <svg", "Learn more about me <svg"),

    # ---- footer ----
    ("Privātuma politika", "Privacy policy"),
    ("© 2026 Ansoneri · Rīga", "© 2026 Ansoneri · Riga"),
]

# Text that may keep Latvian (proper names with diacritics, etc.). Exact strings, checked after translation.
ALLOW = set()

LV_CHARS = re.compile("[āčēģīķļņšūžĀČĒĢĪĶĻŅŠŪŽ]")
# Common Latvian words without diacritics, to catch leftovers the character check cannot see.
LV_WORDS = re.compile(r"(?<![\w#.-])(un|ar|tu|tev|tevi|tavs|tava|tavu|tavas|kas|ir|nav|vai|bez|uz|lai|kad|ja|pats|pirmais|solis|profils|klienti|klientu|metode|gadi|reize|cena|miers|miegs|restarts|virziens|starptautiski|testi|saruna|treneris|sadarbība)(?![\w-])", re.I)
# Attributes whose values are read or heard by visitors
TEXT_ATTRS = {"alt", "aria-label", "title", "placeholder", "content", "data-t", "data-d", "label"}


def translate(src):
    order = sorted(range(len(TABLE)), key=lambda i: -len(TABLE[i][0]))  # stable: longest first
    out, missing = src, []
    for i in order:
        lv, en = TABLE[i]
        if lv not in out:
            missing.append(lv)
            continue
        out = out.replace(lv, en)
    return out, missing


def rel(url):
    """Rewrite one relative URL for a page that lives one folder down (/en/)."""
    u = url.strip()
    if not u or re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|/|#|\.\./)", u, re.I):
        return url
    if u.startswith("profils.html"):
        rest = u[len("profils.html"):]
        hash_ = ""
        if "#" in rest:
            rest, hash_ = rest.split("#", 1)
            hash_ = "#" + hash_
        q = re.sub(r"lang=\w+", "lang=en", rest) if "lang=" in rest else rest + ("&" if rest.startswith("?") else "?") + "lang=en"
        return "../profils.html" + q + hash_
    return "../" + u


def rewrite_urls(s):
    s = re.sub(r'(\b(?:src|href|poster)=)(["\'])(.*?)\2', lambda m: m.group(1) + m.group(2) + rel(m.group(3)) + m.group(2), s)
    s = re.sub(r'(\bsrcset=)(["\'])(.*?)\2',
               lambda m: m.group(1) + m.group(2) + ", ".join(
                   " ".join([rel(p.split()[0])] + p.split()[1:]) for p in m.group(3).split(",") if p.strip()) + m.group(2), s)
    s = re.sub(r'url\((["\']?)([^)"\']*)\1\)', lambda m: "url(" + m.group(1) + rel(m.group(2)) + m.group(1) + ")", s)
    return s


def js_strings(code):
    """Yield (offset, text) for string literals in JS, skipping comments."""
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if code.startswith("//", i):
            j = code.find("\n", i); i = n if j < 0 else j
        elif code.startswith("/*", i):
            j = code.find("*/", i + 2); i = n if j < 0 else j + 2
        elif c in "\"'`":
            j = i + 1
            while j < n and code[j] != c:
                j += 2 if code[j] == "\\" else 1
            yield i, code[i + 1:j]
            i = j + 1
        else:
            i += 1


def bad(text):
    t = html.unescape(text).strip()
    if not t or t in ALLOW:
        return False
    return bool(LV_CHARS.search(t) or LV_WORDS.search(t))


class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack, self.hits = [], []

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        for k, v in attrs:
            if v is not None and k in TEXT_ATTRS and bad(v):
                self.hits.append((line, f'{tag}[{k}]', v))
        if tag in ("script", "style"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1] == tag:
            self.stack.pop()

    def handle_data(self, data):
        line = self.getpos()[0]
        if self.stack and self.stack[-1] == "style":
            return
        if self.stack and self.stack[-1] == "script":
            for off, s in js_strings(data):
                if bad(s):
                    self.hits.append((line + data.count("\n", 0, off), "script string", s))
            return
        if bad(data):
            self.hits.append((line, "text", data.strip()))


def main():
    src = open(SRC, encoding="utf-8").read()
    out, missing = translate(src)
    if missing:
        print(f"build_en: {len(missing)} table entr{'y is' if len(missing) == 1 else 'ies are'} no longer found in index.html "
              "(the Latvian copy changed - update TABLE in tools/build_en.py):", file=sys.stderr)
        for lv in missing:
            print("  - " + lv, file=sys.stderr)
        sys.exit(2)
    out = rewrite_urls(out)
    if "—" in out:
        print("build_en: the English contains an em dash; use a short hyphen", file=sys.stderr)
        sys.exit(2)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        f.write(out)

    scan = Scan()
    scan.feed(out)
    if scan.hits:
        print(f"build_en: wrote en/index.html, but {len(scan.hits)} Latvian leftover(s) remain:", file=sys.stderr)
        for line, where, s in scan.hits:
            print(f"  en/index.html:{line}  {where}: {s[:160]}", file=sys.stderr)
        sys.exit(1)
    print(f"build_en: wrote en/index.html ({len(TABLE)} entries applied, no Latvian left)")


if __name__ == "__main__":
    main()
