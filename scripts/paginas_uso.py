"""Páginas por uso ("luces para fiestas en Mendoza"), para lo que la gente busca en Google.
Lo ejecuta paginas_producto.py (usa sus variables). Productos, stock y precios salen solos del catálogo."""
def _es(x, *p): return any(re.search(q, x['nombre'], re.I) for q in p)
_ilu = lambda x: x['categoria'] == 'Iluminación'
_par = lambda x: x['categoria'] == 'Parlantes y amplificación'
_mic = lambda x: x['categoria'] == 'Micrófonos'
_dj = lambda x: x['categoria'] == 'DJ y consolas'
_hum = lambda x: x['categoria'] == 'Máquinas de humo'
f_tachos = lambda x: _ilu(x) and _es(x, r'\btacho', r'bañador led compacto') and not _es(x, r'par[aá]bola', r'z[oó]calo')
f_laser = lambda x: _ilu(x) and _es(x, r'^(luz )?l[aá]ser', r'^efecto led', r'^spiro') and not _es(x, 'puntero')
f_bola = lambda x: _es(x, r'^esfera', r'^motor.*(bola|esfera)', r'^pin spot')
f_maq = lambda x: _hum(x) and _es(x, r'^m[aá]quina', r'^pistola')
f_liq = lambda x: _hum(x) and _es(x, r'^l[ií]quido', r'^pack \d l[ií]quido')
f_cab = lambda x: _ilu(x) and _es(x, r'^cabezal', r'^movil moving') 
f_lasbol = lambda x: _ilu(x) and _es(x, r'l[aá]ser', r'tornado', r'legend') and not _es(x, 'puntero', r'^efecto', r'^spiro', r'esfera', r'\bgem\b', r'vertigo', r'galaxy')
f_cbeam = lambda x: _ilu(x) and _es(x, r'cabezal', r'moving', r'beamer', r'\bhalo\b') and _es(x, r'beam') and not _es(x, r'^l[aá]mpara')
f_cab = lambda x: _ilu(x) and _es(x, r'^cabezal', r'^movil moving', r'^rack.*cabezal', r'^combo.*cabezal', r'cabezal (doble cara|m[oó]vil)') and not _es(x, r'^l[aá]mpara')
f_efbol = lambda x: _ilu(x) and _es(x, r'^efecto', r'spiro', r'octobeam', r'moonflower', r'matrix', r'\bgem\b', r'galaxy', r'sunray', r'vertigo', r'gressor', r'mushtec', r'beamtec', r'cuatrotec', r'solar efecto', r'light team')
f_tabol = lambda x: _ilu(x) and _es(x, r'\btacho', r'^spot .*led', r'^barra led', r'^barral', r'washer', r'^gbr par led', r'^kit .*spot') and not _es(x, 'negra')
f_clas = lambda x: _ilu(x) and _es(x, r'^esfera', r'^motor.*(bola|esfera)', r'^pin spot', r'strob')
f_activo = lambda x: _par(x) and _es(x, r'^(bafle|parlante|jbl).*(activo|potenciado)') and not _es(x, r'subwoofer', r'pasivo woofer', r'^parlante.*pasivo')
f_bater = lambda x: _par(x) and re.search(r'bater[ií]a|recargable', x['nombre'] + ' ' + (x.get('descripcion') or '') + ' ' + (x.get('caracteristicas') or ''), re.I) and _es(x, r'port[aá]til', 'bater[ií]a') and not _es(x, 'mini mp3', '^caja')
f_sub = lambda x: _par(x) and _es(x, r'subwoofer', r'sublow', r'sub ?array') and _es(x, 'activo', 'potenciad')
f_cons = lambda x: _dj(x) and _es(x, r'^(consola|mezcladora|mixer)') and not _es(x, 'para dj', 'mixer kg4', 'dmx')
f_inal = lambda x: _mic(x) and _es(x, r'^(set|par|kit|micr[oó]fono|sistema).*(inal[aá]mbric|uhf)') and not _es(x, 'para inalambricos')
f_dina = lambda x: _mic(x) and _es(x, r'din[aá]mic', r'\bsm58', r'pro ?33') and not _es(x, 'inal[aá]mbric', 'uhf')
f_vinc = lambda x: _mic(x) and _es(x, 'vincha', 'solapero', 'corbatero') and not _es(x, 'celular', r'\bpc\b', '^soporte')
f_contr = lambda x: _es(x, r'ddj', r'xdj', r'^controlador dj')
f_aur = lambda x: x['categoria'] == 'Auriculares' and _es(x, r'^auricular') and not _es(x, 'gamer', 'miniplug')
f_plato = lambda x: _es(x, r'^(pioneer|bandeja).*(plx|bandeja giradisco)')
f_placa = lambda x: _dj(x) and _es(x, r'^(interfaz|placa de|behringer um)')
f_cond = lambda x: _mic(x) and _es(x, 'condens') and not _es(x, 'soporte', 'cuello')
f_monit = lambda x: _es(x, r'^monitor(es)? .*estudio')
f_dmx = lambda x: _es(x, r'^(consola|controlador|interface).*dmx')
_cab = lambda x: x['categoria'] == 'Cables y conectores'
f_xlr = lambda x: _cab(x) and _es(x, r'^cable.*(xlr|canon|dmx)', r'^cable de micr') and not _es(x, 'mini ?plug', r'\brca')
f_fxlr = lambda x: _cab(x) and _es(x, 'neutrik', 'speakon', r'^ficha plug', r'conector.*(xlr|canon)') and not _es(x, r'^cable')
f_spk = lambda x: _cab(x) and _es(x, r'^cable.*speakon')
f_rca = lambda x: _cab(x) and _es(x, r'^cable.*(rca|mini ?plug|plug)') and not _es(x, r'super video')
f_rf = lambda x: _cab(x) and _es(x, r'\bbnc', r'\buhf', r'\bsma\b', r'\btnc')
f_woof = lambda x: _par(x) and _es(x, r'^woofer', r'^parlante (woofer|leea woofer|selenium|jbl selenium|pasivo tecshow|tecshow|8 pulgadas|15 pulgadas|jahro)') and not _es(x, 'bafle', 'bluetooth', 'port[aá]til')
f_driv = lambda x: _par(x) and _es(x, r'^driver', r'^(super )?tweeter', r'^combo de 2 driver')
f_rep = lambda x: _par(x) and _es(x, r'^repuesto', 'repuesto para driver', r'^divisor', r'^corneta')
f_crio = lambda x: x['categoria'] == 'Instrumentos' and _es(x, r'^guitarra (cl[aá]sica|criolla)')
f_acgui = lambda x: x['categoria'] == 'Instrumentos' and _es(x, 'hetfield', 'afinador', 'capodastro', 'banquito', 'atril', r'soporte.*guitarra') and not _es(x, 'huevos', 'maraca')
f_cuer = lambda x: x['categoria'] == 'Instrumentos' and _es(x, r'^cuerdas.*(criolla|cl[aá]sica|nailon|nylon)', r'^encord.*(criolla|cl[aá]sica|nailon|nylon)')
f_negra = lambda x: _ilu(x) and _es(x, 'luz negra', r'cosmo uv', r'ultravioleta')
f_uvc = lambda x: _ilu(x) and _es(x, r'\buv\b') and not _es(x, 'luz negra', 'cosmo uv', 'cabezal', 'gressor')
USOS = [
 dict(u='luces-para-fiestas-mendoza', t='Luces para fiestas en Mendoza', d='Luces LED, láser, bola espejada y máquinas de humo para cumpleaños, 15 y casamientos. Asesoramiento en el centro de Mendoza y envíos a todo el país.',
  l='Para que una fiesta se vea bien no hace falta comprar todo. Con dos o cuatro tachos de color, un efecto y un poco de humo ya cambia el ambiente. Acá te contamos por dónde empezar.',
  g=[('Tachos LED: el color del salón', 'Son la base. Pintan paredes, mesa y pista. Para un living o quincho alcanzan dos; para un salón, conviene pensar en cuatro o más, repartidos en las esquinas.', f_tachos),
     ('Láser y efectos: el movimiento', 'Se ponen apuntando a la pista. Muchos se mueven solos con la música. El láser va siempre por arriba de la altura de los ojos.', f_laser),
     ('Bola espejada', 'El clásico. Necesita un motor que la haga girar y una luz puntual que le pegue.', f_bola),
     ('Máquinas de humo', 'El humo hace que los haces de luz se vean en el aire. Sin humo, el láser se ve solo donde pega.', f_maq)],
  q=[('¿Qué compro primero si tengo poco presupuesto?', 'Dos tachos LED de color. Después sumás un efecto y, por último, el humo.'),
     ('¿Hace falta una consola DMX?', 'No para empezar. Muchas luces traen modo automático y modo audiorrítmico. La consola sirve cuando querés manejar todo junto.')]),
 dict(u='sonido-para-iglesias-mendoza', t='Sonido para iglesias en Mendoza', d='Bafles activos, consolas, micrófonos y cables para iglesias y templos. Te ayudamos a elegir según el tamaño del salón. Envíos a todo el país.',
  l='En una iglesia lo más importante es que la palabra se entienda en todos los bancos. Después viene la música. Por eso conviene elegir primero micrófonos y bafles, y dejar la consola para cuando sepas cuántos canales necesitás.',
  g=[('Micrófonos de vincha para predicar', 'Dejan las manos libres y mantienen siempre la misma distancia a la boca.', lambda x: f_vinc(x) and _es(x, 'inal[aá]mbric')),
     ('Micrófonos inalámbricos de mano', 'Para quien canta, lee o da testimonio.', lambda x: f_inal(x) and not _es(x, 'vincha')),
     ('Bafles activos', 'Ya traen el amplificador adentro: enchufás, conectás la consola y listo. Van delante de los micrófonos, para evitar el acople.', f_activo),
     ('Consolas', 'Contá los micrófonos e instrumentos que se usan juntos y sumá algunos canales de más: esa es la medida que necesitás.', f_cons),
     ('Micrófonos con cable para coro e instrumentos', 'Rinden mucho, no usan pilas y son más económicos.', f_dina)],
  q=[('¿Por qué se acopla el sonido?', 'Casi siempre porque el micrófono está delante del bafle o muy cerca. Poné los bafles más adelante que los micrófonos y bajá los que no se usan.'),
     ('¿Cuántos micrófonos necesito?', 'Uno para quien predica, uno para quien dirige y uno por cada voz o instrumento que quieras reforzar.')]),
 dict(u='equipos-para-dj-mendoza', t='Equipos para DJ en Mendoza', d='Controladores Pioneer DJ, auriculares, mixers y bafles para empezar o crecer como DJ. Retiro en el centro de Mendoza y envíos a todo el país.',
  l='Para empezar necesitás tres cosas: un controlador, auriculares y dónde escucharte. La computadora o el celular ponen la música.',
  g=[('Controladores', 'Uno de 2 canales alcanza para aprender y para tocar en fiestas. Fijate con qué programa trabaja antes de elegir.', f_contr),
     ('Auriculares', 'Con ellos escuchás el tema que viene antes de que suene en la pista. Tienen que aislar bien.', f_aur),
     ('Bandejas', 'Para tocar o escuchar vinilos.', f_plato),
     ('Bafles activos', 'Se conectan directo al controlador, sin amplificador aparte.', f_activo)],
  q=[('¿Puedo empezar sin experiencia?', 'Sí. Un controlador de 2 canales es el camino más usado para aprender.'),
     ('¿Necesito una potencia?', 'Con bafles activos, no: ya la traen adentro.')]),
 dict(u='parlantes-para-fiestas-mendoza', t='Parlantes para fiestas y eventos en Mendoza', d='Bafles potenciados con Bluetooth, parlantes con batería y subwoofers para fiestas, salones y eventos. Retiro en Mendoza y envíos a todo el país.',
  l='La pregunta no es solo cuántos watts tiene. Importa cuánta gente va, si es adentro o al aire libre y si hay enchufe cerca.',
  g=[('Con batería, para llevar a todos lados', 'Ideales para patio, plaza o clase de baile, donde no hay enchufe a mano.', f_bater),
     ('Bafles potenciados', 'Para salones y fiestas más grandes. Al aire libre el sonido se pierde más, así que conviene ir a un equipo más grande o usar dos.', f_activo),
     ('Subwoofers', 'Suman los graves que se sienten en el pecho. Se usan junto con los bafles, no en su lugar.', f_sub)],
  q=[('¿Qué es la potencia RMS?', 'La que el parlante puede entregar de forma continua. Es la que sirve para comparar; la "pico" siempre es un número más alto.'),
     ('¿Los puedo conectar al celular?', 'Los que tienen Bluetooth, sí. En cada producto figura si lo tiene.')]),
 dict(u='maquinas-de-humo-mendoza', t='Máquinas de humo en Mendoza', d='Máquinas de humo de 400 a 2000 W y líquido, para fiestas, bandas y boliches. Retiro en el centro de Mendoza y envíos a todo el país.',
  l='El humo es lo que hace visibles las luces. La potencia se elige por el tamaño del lugar: las chicas son para casas y quinchos; las de 900 W para arriba, para salones y escenarios.',
  g=[('Máquinas de humo', 'Se calientan unos minutos antes de tirar el primer disparo. Muchas vienen con control remoto.', f_maq),
     ('Líquido', 'Usá siempre líquido para máquina de humo. Otros líquidos la arruinan.', f_liq)],
  q=[('¿Cada cuánto se limpia?', 'Si la usás seguido, conviene limpiarla de vez en cuando para que no se tape. Y no la guardes con líquido por meses.'),
     ('¿Se puede usar en cualquier salón?', 'Preguntá antes: el humo puede activar los detectores de incendio. Y dejá siempre algo de ventilación.')]),
 dict(u='microfonos-inalambricos-mendoza', t='Micrófonos inalámbricos en Mendoza', d='Micrófonos inalámbricos UHF de mano, vincha y corbateros para eventos, clases, iglesias y karaoke. Retiro en Mendoza y envíos a todo el país.',
  l='De mano, de vincha o corbatero: cada uno sirve para algo distinto. Lo primero es saber si vas a cantar, hablar o moverte.',
  g=[('De mano y sets dobles', 'Para cantar, animar o pasar de una persona a otra.', lambda x: f_inal(x) and not _es(x, 'vincha')),
     ('De vincha y corbateros', 'Para profes, predicadores, guías y presentadores: dejan las manos libres.', f_vinc)],
  q=[('¿Qué diferencia hay entre UHF y VHF?', 'Son bandas de frecuencia distintas. Los UHF son los más usados hoy en eventos.'),
     ('¿Cómo evito que se corte?', 'Poné el receptor a la vista del micrófono, sin paredes en el medio, y arrancá cada evento con pilas nuevas o carga completa.')]),
 dict(u='iluminacion-para-boliches-y-salones', t='Iluminación para boliches y salones de fiestas', d='Láser Tornado y Legend con app, cabezales beam, wash y spot, efectos LED, tachos, esferas y consolas DMX para boliches, salones y escenarios. Asesoramiento en Mendoza y envíos a todo el país.',
  l='Un salón o boliche trabaja todos los fines de semana, así que conviene pensar un equipo que crezca: base de tachos, cabezales para el movimiento, láser para el momento fuerte y una consola que maneje todo.',
  g=[('Láser show: Tornado, Legend y más', 'Los full color RGB dibujan logos, textos y animaciones. Muchos se manejan desde el celular con una app o con DMX/ILDA. Tienen que instalarse para que el haz no llegue a los ojos del público.', f_lasbol, 16),
     ('Cabezales móviles beam', 'Haces finos y muy intensos que cortan el humo. Son los que hacen el show del boliche.', f_cbeam, 12),
     ('Cabezales wash, spot y doble cara', 'Wash baña de color, spot proyecta dibujos (gobos) y los doble cara combinan efectos.', f_cab, 12),
     ('Efectos LED', 'Derby, moonflower, octobeam y efectos 4 en 1: mucho movimiento con un solo equipo.', f_efbol, 12),
     ('Tachos y barras LED', 'El color de fondo de todo el salón.', f_tabol, 8),
     ('Esferas, estrobos y clásicos', 'La bola de espejos con pin spot nunca falla.', f_clas, 8),
     ('Humo para que se vean los haces', 'Sin humo, los beam y el láser casi no se ven.', f_maq, 4),
     ('Consolas y control DMX', 'Con un solo cable en cadena manejás todas las luces desde un lugar.', f_dmx, 8)],
  q=[('¿Qué láser conviene para un boliche?', 'Para dibujar logos y animaciones, uno full color RGB con DMX o app, como los Tornado o Legend. Para salones chicos alcanza con uno de 1 a 3 W.'),
     ('¿Conviene comprar todo junto?', 'No hace falta. Si elegís luces con DMX desde el principio, después podés ir sumando y manejar todo desde la misma consola.'),
     ('¿Qué necesito para conectar todo por DMX?', 'Luces con DMX, un control y cable DMX. Se conectan una detrás de otra y a cada una se le da su dirección.')]),
 dict(u='home-studio-mendoza', t='Equipos para home studio en Mendoza', d='Placas de audio, micrófonos condenser y monitores para grabar en casa, podcast y streaming. Retiro en el centro de Mendoza y envíos a todo el país.',
  l='Para grabar voz o guitarra en casa alcanza con una placa de audio, un micrófono y auriculares. Los monitores vienen después, cuando empezás a mezclar.',
  g=[('Placas de audio', 'Conectan el micrófono y los instrumentos a la computadora. Para una persona alcanza con 1 o 2 entradas.', f_placa),
     ('Micrófonos condenser', 'Captan más detalle que los dinámicos. Casi todos los XLR necesitan phantom de 48 V: fijate que la placa lo tenga.', f_cond),
     ('Monitores de estudio', 'Suenan parejo, sin inflar los graves, para que la mezcla después funcione en cualquier parlante.', f_monit),
     ('Auriculares', 'Para grabar sin que el sonido se meta en el micrófono, conviene que sean cerrados.', f_aur)],
  q=[('¿Sirve un micrófono USB?', 'Para podcast, clases y streaming, sí: va directo a la computadora, sin placa.'),
     ('¿Condenser o dinámico?', 'Si tu pieza es silenciosa, condenser. Si hay mucho ruido o eco, un dinámico cerca de la boca suele dar mejor resultado.')]),
 dict(u='conectores-y-cables-de-audio-mendoza', t='Conectores y cables de audio en Mendoza', d='Fichas Neutrik, XLR, Speakon, plug, cables de micrófono, DMX y bafle en el centro de Mendoza. Envíos a todo el país.',
  l='Casi todas las fallas de un evento terminan siendo un cable o una ficha. Acá tenés los más usados, armados o para soldar, con precio y stock.',
  g=[('Cables de micrófono y DMX', 'Con fichas XLR (canon). Al ser balanceados, aguantan tiradas largas sin meter ruido.', f_xlr, 8),
     ('Fichas y conectores para armar', 'Si ya tenés el cable, cambiás solo la ficha.', f_fxlr, 8),
     ('Cables Speakon para bafles', 'Van de la potencia al bafle pasivo. Traban, así que no se salen con un tirón.', f_spk),
     ('Cables RCA, plug y miniplug', 'Para conectar celular, computadora, consola o bandeja.', f_rca, 8),
     ('Conectores BNC, UHF, SMA y TNC', 'Para antenas, radio y video.', f_rf, 8)],
  q=[('¿Sirve un cable de micrófono para las luces DMX?', 'En tramos cortos muchas veces funciona, porque la ficha es la misma. Para instalaciones largas conviene cable DMX, que está hecho para esa señal.'),
     ('¿Puedo usar un cable de instrumento para un bafle pasivo?', 'No conviene: es finito para esa potencia y se puede calentar. Para bafles va cable de parlante.')]),
 dict(u='woofers-y-drivers-mendoza', t='Woofers, drivers y repuestos de parlantes en Mendoza', d='Woofers de 8 a 18 pulgadas, drivers, tweeters, repuestos y divisores de frecuencia: JBL Selenium, Leea, Jahro, Tecshow. Envíos a todo el país.',
  l='Si se quemó un parlante, no hace falta tirar el bafle. Mirá en la etiqueta del que tenés tres datos: medida, impedancia (ohms) y potencia RMS.',
  g=[('Woofers', 'Son los que hacen los graves. El reemplazo tiene que ser de la misma medida y los mismos ohms.', f_woof, 12),
     ('Drivers y tweeters', 'Hacen los agudos. En los drivers, fijate también si van con rosca o con tornillos.', f_driv, 8),
     ('Repuestos, cornetas y divisores', 'A veces alcanza con cambiar el diafragma y no todo el driver.', f_rep, 8)],
  q=[('¿Qué pasa si pongo un parlante de otra impedancia?', 'Si tiene menos ohms, le exige más al amplificador y lo puede quemar. Lo seguro es poner los mismos ohms que tenía.'),
     ('¿Cómo sé cuál me sirve?', 'Mandanos una foto de la etiqueta del parlante roto por WhatsApp y te decimos cuál lo reemplaza.')]),
 dict(u='guitarras-para-empezar-mendoza', t='Guitarras criollas para empezar en Mendoza', d='Guitarras criollas Gracia para aprender, afinadores, capodastros, cuerdas y accesorios. Retiro en el centro de Mendoza y envíos a todo el país.',
  l='Para aprender, la criolla es la más elegida: las cuerdas de nailon son más blandas para los dedos y no necesita amplificador.',
  g=[('Guitarras criollas', 'Las 4/4 son de tamaño adulto. Si es para un chico, contanos la edad y te decimos si le va bien de medida.', f_crio),
     ('Lo que conviene sumar', 'El afinador es lo primero. Una guitarra desafinada le saca las ganas a cualquiera.', f_acgui),
     ('Cuerdas para criolla', 'Nunca pongas cuerdas de acero en una criolla: la tensión puede dañarla. Para criolla van de nailon.', f_cuer)],
  q=[('¿Cada cuánto se cambian las cuerdas?', 'Cuando suenan apagadas o les cuesta mantener la afinación. Si se practica seguido, cada unos meses.'),
     ('¿Es un buen regalo de Reyes?', 'Sí, sobre todo si viene con afinador, así se puede empezar a tocar el mismo día.')]),
 dict(u='luz-negra-fiesta-fluo-mendoza', t='Luz negra para fiestas flúo en Mendoza', d='Tachos y barras de luz negra UV para fiestas flúo, cumpleaños de 15 y egresados. Retiro en el centro de Mendoza y envíos a todo el país.',
  l='La luz negra hace brillar todo lo blanco y lo flúo: remeras, pulseras, maquillaje y carteles. Cuanto más oscuro el lugar, mejor queda.',
  g=[('Luz negra', 'Tachos y barras que dan solo luz UV. Ponelos apuntando a la pista, desde dos lados distintos.', f_negra),
     ('Tachos de color que también tienen UV', 'Te sirven para la fiesta flúo y para cualquier otra. Son la compra más rendidora.', f_uvc),
     ('Para completar', 'Un láser o efecto le da movimiento a la pista.', f_laser)],
  q=[('¿Cuántas luces necesito?', 'Para un living o quincho alcanzan dos. En un salón, repartí cuatro o más para que no queden zonas apagadas.'),
     ('¿Es peligrosa la luz negra?', 'No hay que mirarla fijo de cerca. Colgala por arriba de la altura de los ojos, como cualquier luz fuerte.')]),
]
CSS2 = CSS + """.ent{font-size:18px;max-width:70ch}.uso h2{margin-bottom:4px}.uso .sub{margin:0 0 12px;max-width:75ch}.car{position:relative;margin-bottom:8px}.rel.r4{display:flex;gap:12px;overflow-x:auto;scroll-snap-type:x mandatory;scroll-behavior:smooth;scrollbar-width:none;padding:2px 0 6px}.rel.r4::-webkit-scrollbar{display:none}.rel.r4 a{flex:0 0 calc((100% - 48px)/5);scroll-snap-align:start;min-width:0}.fl{position:absolute;top:38%;z-index:2;width:38px;height:38px;border-radius:50%;border:0;background:#fff;box-shadow:0 2px 8px rgba(0,0,0,.25);font-size:22px;line-height:1;cursor:pointer;color:#1b1930}.fl.l{left:-14px}.fl.r{right:-14px}.cta{background:#1d1a30;color:#fff;border-radius:14px;padding:22px;margin:32px 0}.cta p{margin:0 0 4px}.cta .b{max-width:340px}.otros{display:flex;flex-wrap:wrap;gap:10px}.otros a{background:#fff;border-radius:20px;padding:9px 16px;text-decoration:none}@media(max-width:820px){.rel.r4 a{flex-basis:calc((100% - 12px)/2.2)}.fl{display:none}.cta .b{max-width:none}}"""
def _elige(f, usados, n=4):
    r = [x for x in cat if x.get('sku') in SLUG and x.get('stock') != 'No' and float(x.get('precio') or 0) and 'http' in x.get('imagenes', '') and x.get('condicion') != 'Usado' and f(x)]
    r.sort(key=lambda x: (-numv(x.get('vendidos')), float(x['precio'])))
    out, v = [], set()
    for x in r:
        k = ' '.join(re.findall(r'[a-z]*\d+[a-z]*', x['nombre'].lower())[:2]) or x['nombre'].lower()[:22]
        if x['sku'] in usados or k in v: continue
        v.add(k); out.append(x)
        if len(out) == n: break
    usados.update(x['sku'] for x in out); return out
for U in USOS:
    us, H, items = set(), '', []
    for h, p, f, *n in U['g']:
        s = _elige(f, us, *n)
        if not s: continue
        items += s
        H += f'<h2>{E(h)}</h2><p class="sub">{E(p)}</p><div class="car"><button class="fl l" aria-label="Anteriores" onclick="mv(this,-1)">‹</button><div class="rel r4">' + ''.join(f'<a href="/p/{SLUG[y["sku"]]}/"><img src="{E(re.split(r"[ ,]+", y["imagenes"].strip())[0])}" alt="{E(y["nombre"])}" loading="lazy"><span>{E(y["nombre"])}</span><b>{precio(float(y["precio"]))}</b></a>' for y in s) + '</div><button class="fl r" aria-label="Siguientes" onclick="mv(this,1)">›</button></div>'
    url = f"{SITE}/{U['u']}/"
    ld = [{"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "TecnoShow", "item": SITE + '/'}, {"@type": "ListItem", "position": 2, "name": U['t'], "item": url}]},
          {"@context": "https://schema.org", "@type": "ItemList", "name": U['t'], "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f"{SITE}/p/{SLUG[y['sku']]}/"} for i, y in enumerate(items)]}]
    m = urllib.request.quote(f"Hola TecnoShow! Vi la página de {U['t'].lower()} y quería que me asesoren")
    og = re.split(r'[ ,]+', items[0]['imagenes'].strip())[0] if items else SITE + '/logo.png'
    pg = f"""<!doctype html><html lang="es-AR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(U['t'])} | TecnoShow</title><meta name="description" content="{E(U['d'])}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{E(U['t'])}"><meta property="og:description" content="{E(U['d'])}"><meta property="og:image" content="{E(og)}">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')}</script>
<link rel="icon" href="/logo.png"><style>{CSS2}</style><script defer src="/_vercel/insights/script.js"></script></head><body>
<header class="top"><div><a href="/"><img src="/logo.png" alt="TecnoShow, inicio"></a><form action="/" role="search"><input name="q" placeholder="Buscar productos, marcas y más" aria-label="Buscar productos"><button>Buscar</button></form></div></header>
<nav class="nav" aria-label="Categorías"><div>{NAV}</div></nav><main class="uso">
<p class="mig"><a href="/">Inicio</a> › {E(U['t'])}</p><h1>{E(U['t'])}</h1><p class="ent">{E(U['l'])}</p>{H}
<h2>Preguntas frecuentes</h2>{''.join(f'<p class="sub"><b>{E(a)}</b><br>{E(b)}</p>' for a, b in U['q'])}
<div class="cta"><p><b>¿No sabés cuál te conviene?</b></p><p>Contanos el lugar, cuánta gente va y tu presupuesto. O vení a Salta 1577, Ciudad de Mendoza, de lunes a viernes de 10 a 16, y te asesoramos.</p><a class="b wa" href="https://wa.me/{WA}?text={m}">Consultar por WhatsApp</a></div>
<h2>También buscan</h2><div class="otros">{''.join(f'<a href="/{o["u"]}/">{E(o["t"])}</a>' for o in USOS if o is not U)}</div>
</main><script>function mv(b,d){{const r=b.parentNode.querySelector('.rel');const w=r.clientWidth;if(d>0&&r.scrollLeft+w>=r.scrollWidth-5)r.scrollTo({{left:0}});else r.scrollBy({{left:d*w}})}}</script><footer style="max-width:1120px;margin:24px auto;padding:16px;font-size:14px;color:#555;border-top:1px solid #ddd"><b>TecnoShow</b> · Salta 1577, Ciudad de Mendoza, Argentina · Lunes a viernes de 10 a 16 hs · Tel. y WhatsApp 261 418 9999<br><a href="/envios/">Envíos</a> · <a href="/devoluciones/">Cambios, devoluciones y garantía</a> · <a href="/medios-de-pago/">Medios de pago</a></footer></body></html>"""
    os.makedirs(os.path.join(PUB, U['u']), exist_ok=True); open(os.path.join(PUB, U['u'], 'index.html'), 'w', encoding='utf-8').write(pg)
    urls.append(url)
os.makedirs(os.path.join(PUB, 'h'), exist_ok=True)
json.dump([x['sku'] for x in cat if x.get('stock') == 'No'], open(os.path.join(PUB, 'h', 'agotados.json'), 'w'))
print(len(USOS), 'páginas por uso')
