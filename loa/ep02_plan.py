"""LAST ONE ALIVE - Episode 02 production timeline (audio time, seconds). Source of truth for the shot list.
python3 -m loa.ep02_plan out.html  -> review page (Arabic)"""
import html, sys
END_AUDIO = 385.04; TAIL = 0.0   # the picture ends exactly with the narration file; the fade is inside the last shot
# scene: (title, place/light, countdown, [shot...]) ; shot: (start, narration, action, camera, sound, transition)
S = [
("الافتتاحية: العاصفة جاية", "غابة متجمدة وكوخ خشب معزول، آخر ضوء قبل الليل، ثلج يزيد", "بدون عداد", [
 (0.0, "The storm is coming, and you're running out of time.", "جدار ثلج أبيض يزحف فوق الجبال ويبلع الأشجار، والكوخ صغير تحته وشباكه مضوي", "لقطة واسعة، الكاميرا تندفع بسرعة من الغابة للكوخ", "ريح قوية من أول لحظة، ضربة عميقة", "بداية مباشرة"),
 (3.4, "You're alone in an old wooden cabin", "الشخصية واقفة داخل الكوخ عند الشباك، تفرك يديها ونفَسها ظاهر", "من برا الشباك، تقرب ببطء", "صرير خشب، نار هادية", ""),
 (6.2, "deep inside a frozen forest.", "الكوخ يصغر وسط آلاف الأشجار البيضا", "ترجع لفوق لين يبان إنه وحيد", "ريح بعيدة", ""),
 (9.3, "Outside, the wind is getting stronger, the trees are bending,", "أشجار الصنوبر تنحني والثلج يطيح من أغصانها، غصن ينكسر", "تتبع جانبي مع الريح، ميلان خفيف", "أشجار تتمايل، كسرة غصن", ""),
 (13.7, "and the snow is falling faster than you've ever seen.", "قريب على وجهه ورا الزجاج، عيونه تتبع الثلج، والثلج ينعكس على الزجاج", "قريبة، تقرب أكثر", "ثلج يضرب الزجاج", ""),
 (17.3, "You check your phone. No signal.", "يطلع الجوال، ضو الشاشة على وجهه، يرفعه فوق يدور إشارة", "متوسطة تلف حوله", "نغمة ضغط", ""),
 (20.1, "You try calling for help. Nothing.", "الجوال على أذنه، يمشي خطوتين، ينزله ببطء", "متوسطة تتبع خطواته", "رنة مقطوعة", ""),
 (24.1, "You're on your own.", "ظهره لنا والغرفة فاضية حوله", "واسعة ثابتة تتنفس", "الموسيقى تسكت لحظة", ""),
 (25.4, "You look at the window. A weather warning flashes across your screen.", "يلتفت للشباك، الجوال يهتز ويضوي أحمر، ينزل راسه له بسرعة", "قطع سريع لشاشة الجوال: تحذير عاصفة ثلجية", "صوت إنذار", ""),
 (29.2, "The worst blizzard in decades is heading straight toward your location,", "خريطة الطقس على الشاشة، دوامة بيضا تكبر وتتجه لنقطة موقعه", "تدخل جوا الشاشة", "نبض يتصاعد", ""),
 (33.4, "and it's arriving in less than an hour.", "وجهه، الحواجب ترتفع، نظرة للباب ثم للشباك", "قريبة جدا على العيون", "نبضة قلب", ""),
 (36.3, "You have 24 hours to survive, and you need to prepare.", "العداد يظهر كبير 24:00:00 فوق لقطة العاصفة وعنوان الحلقة", "واسعة، العاصفة تقرب من الكاميرا", "ضربة عميقة ودقة ساعة", "تلاشي للأسود لحظة"),
]),
("التجهيز داخل الكوخ", "غرفة وحدة: موقد نار، طاولة، خزائن، راديو، باب أمامي، باب خلفي، سقف بعوارض", "العداد بالزاوية من 24:00", [
 (41.6, "Now.", "يرمي الجوال على الطاولة وينطلق", "قطع قوي، قريبة على اليد", "ضربة", ""),
 (42.6, "You rush around the cabin.", "يركض من الطاولة للخزانة، شعلة النار تهتز من حركته", "تتبع جانبي سريع", "خطوات على خشب، إيقاع سريع", ""),
 (45.4, "First, you check the food. Two cans of beans.", "يفتح الدرج، يده تحط علبتين على الطاولة", "قريبة على اليدين", "علبة تنحط، مرتين", ""),
 (48.9, "One small bag of crackers. And a half-empty bottle of water.", "كيس بسكويت ينحط، ثم قارورة نصها فاضي والموية تتمايل", "تنزلق على الطاولة مع كل غرض", "كيس، موية تتحرك", ""),
 (54.0, "That's it.", "يوقف ويناظر الثلاث أغراض", "من فوق، يبان قلتها", "سكون", ""),
 (55.0, "You open the cabinets. Nothing.", "يفتح بابين خزانة، رفوف فاضية وغبار", "من داخل الخزانة نشوف وجهه", "صرير باب", ""),
 (58.0, "You check the drawers. Nothing useful.", "يسحب درج ورا درج، ملاعق وحبل، يسكره بقوة", "ثلاث قطعات سريعة", "أدراج تتقفل", ""),
 (61.1, "Then, you remember the woodpile outside.", "يوقف فجأة ويلتفت للشباك، كومة الحطب يغطيها الثلج برا", "من وجهه للشباك بحركة سريعة", "الريح ترجع", ""),
]),
("الحطب برا", "ساحة الكوخ، غروب رمادي، ثلج مايل وريح، مصباح الباب يتأرجح", "العداد شغال", [
 (63.6, "You grab your jacket, open the door,", "يلبس الجاكيت ويرفع القبعة ويسحب الباب، الريح تدفه للداخل", "متوسطة من وراه", "سحاب، الباب ينفتح والريح تنفجر", ""),
 (67.0, "and step into the freezing wind. The cold hits you immediately.", "يطلع خطوة، يغطي وجهه بذراعه، القبعة والحبال ترفرف", "واسعة منخفضة، الكاميرا تهتز", "ريح عالية", ""),
 (71.5, "You hurry toward the woodpile.", "يمشي مايل ضد الريح، رجوله تغوص، آثار خطواته تبان", "تتبع من الجنب", "خطوات ثلج", ""),
 (73.6, "One piece. Two pieces. Three.", "ثلاث حركات: ينفض الثلج ويسحب حطبة ويحطها على ذراعه", "ثلاث قطعات على العد بالضبط", "خشب على خشب، ثلاث مرات", ""),
 (77.0, "You grab as much as you can carry.", "يكوّم الحطب لين يوصل لذقنه", "تلف نص دورة حوله", "أنفاس", ""),
 (79.6, "But suddenly, a massive gust of wind throws snow directly into your face.", "موجة ثلج تدخل من طرف الشاشة وتضربه، راسه يرجع والحطب يهتز", "الكاميرا تنضرب معه، الشاشة تبيض", "هبة قوية", "تبييض بالثلج"),
 (85.2, "You stumble. Your flashlight falls into the snow.", "يتعثر على ركبة، المصباح يطيح بحركة بطيئة وضوه يدور ويغوص", "بطيئة، تتبع المصباح", "طيحة مكتومة", ""),
 (88.9, "You quickly pick it up and rush back inside.", "يغرس يده بالثلج، يطلع المصباح ويركض للباب المضوي", "تتبع من وراه", "خطوات سريعة", ""),
 (92.2, "You slam the door shut. That was close.", "يقفل الباب بكتفه ويسند ظهره عليه، صدره يطلع وينزل", "قريبة ثم ترجع", "الباب ينقفل، الريح تنكتم", ""),
]),
("الموية والراديو", "الكوخ دافي بضو النار، الليل نزل برا", "العداد شغال", [
 (95.4, "You stack the wood beside the fireplace.", "ينزل على ركبته ويرص الحطب، ضو النار يتحرك على وجهه", "متوسطة منخفضة", "حطب، طقطقة نار", ""),
 (99.7, "Then you fill every container you can find with water", "قدر وإبريق وعلبة يمتلون واحد ورا الثاني", "تنزلق على الأواني", "موية تنصب", ""),
 (102.9, "while the pipes are still working.", "الحنفية ترجف، الموية تتقطع وتتجمد نقطة على طرفها", "قريبة", "مواسير تطق", ""),
 (104.6, "You turn on the radio. Static.", "يدور المفتاح، لمبة الراديو تضوي", "قريبة على اليد ثم وجهه", "تشويش", ""),
 (108.3, "You change the frequency. More static.", "المؤشر يمشي على الأرقام، وهو مقرب أذنه", "من جنب المؤشر", "تشويش يتغير", ""),
 (111.6, "Then a voice breaks through.", "يرفع راسه، عيونه تفتح", "تقرب بسرعة", "إشارة تصفى", ""),
 (113.2, "“Attention, a severe blizzard is approaching. All roads are closing.", "طريق الجبل: حاجز ينزل ولمبات صفرا، والثلج يمسح الطريق", "واسعة من فوق", "طبقة راديو تحت الكلام، الصوت نفسه ما يتغير", ""),
 (118.4, "Residents in remote areas should remain indoors.” The message cuts off.", "على الراديو، اللمبة ترمش وتطفى مع نهاية الجملة", "قريبة على الراديو", "انقطاع", ""),
 (123.6, "You stare at the radio. This is getting serious.", "جالس ساكت، ظله يكبر على الجدار وراه", "ترجع ببطء", "نغمة منخفضة", "تعتيم"),
]),
("بعد ٤ ساعات: العاصفة تضرب", "ليل، بياض برا الشباك، الكوخ يهتز، لمبة معلقة تتأرجح", "بطاقة 20:00:00", [
 (127.4, "Four hours later, the blizzard hits.", "جدار الثلج يضرب الكوخ وتختفي الغابة كلها", "واسعة ثم الكاميرا تنضرب", "اصطدام قوي", "بطاقة الوقت"),
 (130.6, "The entire cabin shakes.", "اللمبة تتأرجح، علبة تطيح، يمسك الطاولة", "مائلة تهتز", "خشب يرتج", ""),
 (133.0, "Snow crashes against the windows.", "الثلج يتراكم على الزجاج وشرخ صغير يظهر", "من الداخل قريبة", "ضربات ثلج", ""),
 (137.2, "The wind screams through every crack in the walls.", "خيوط ثلج تدخل من شقوق الخشب، يسد شق بقماشة", "تتبع على الجدار لين توصل يده", "صفير ريح", ""),
 (140.5, "You try looking outside, but you can barely see your own hand.", "يفتح الباب شوي ويمد يده وتختفي بالبياض", "من عينه هو", "ريح عالية", ""),
 (145.1, "Then, bang! What was that?", "الباب ينضرب، يقفز لورا", "قطع على الضربة بالضبط، هزة", "ضربة على الباب", ""),
 (148.8, "You jump back. You slowly approach the door.", "يقرب خطوة خطوة، يده ممدودة وظله قدامه", "منخفضة من جهة الباب", "نبض قلب، خشب", ""),
 (152.2, "Another impact. Bang!", "الباب ينتفخ والثلج ينفض من أطرافه", "قريبة على الباب", "ضربة أقوى", ""),
]),
("الباب يندفن", "باب الكوخ من الجهتين، الثلج لنص الباب ويزيد", "العداد شغال", [
 (154.6, "You realize the snow is piling up against the entrance.", "مقطع للكوخ من الجنب: الثلج يطلع على الباب من برا وهو واقف وراه", "مقطع جانبي، تطلع مع الثلج", "ثلج ينزلق", ""),
 (158.0, "If it keeps going, you could become trapped inside.", "وجهه، يناظر الباب ثم الغرفة", "قريبة", "نغمة توتر", ""),
 (160.6, "You grab a shovel and try clearing the snow from the doorway,", "يمسك المجرفة ويحفر، كل دفعة ثلج تطير", "تتبع الحركة يمين ويسار", "مجرفة بالثلج", ""),
 (163.6, "but the wind is too strong. Every time you remove some snow, more rushes back in.", "يزيح كومة وترجع أكبر منها وتطيح على رجوله", "ثابتة يبان فيها تعبه", "انهيار ثلج صغير", ""),
 (168.0, "You can't keep up. You retreat inside.", "يدفع الباب بجسمه كله لين ينقفل ويطيح جالس", "تنزل معه للأرض", "الباب ينقفل، نفس قوي", "تعتيم"),
]),
("بعد ٨ ساعات: البرد والمؤن", "الكوخ أزرق والدفا بس حول النار، جليد على الشباك من الداخل", "بطاقة 16:00:00", [
 (171.4, "Eight hours later, the cabin is freezing.", "الجليد يزحف على الزجاج والموية تتجمد بالقدر", "تقرب على الجليد", "جليد يطقطق", "بطاقة الوقت"),
 (174.4, "The fireplace is still burning, but the temperature keeps dropping.", "ميزان الحرارة ينزل، وهو جالس يرجف عند النار", "من الميزان للشخصية", "نغمة تنزل", ""),
 (177.2, "You throw another log into the fire.", "يرمي حطبة ويطلع شرر", "من داخل الموقد", "شرر", ""),
 (179.0, "Then you check your supplies. Only a few pieces of wood remain.", "يلف براسه: ثلاث حطبات بس", "تنزلق على الحطب", "", ""),
 (182.0, "Your food is running low, and your water bottle is almost empty.", "علبة فاضية، يقلب القارورة وتنزل آخر نقطة", "قريبتين ورا بعض", "نقطة موية", ""),
 (186.3, "You turn on the radio again. This time, you hear something.", "يلف المفتاح ويده ترجف، يوقف", "متوسطة تقرب", "تشويش ثم صوت", ""),
 (190.0, "“A rescue team is searching the mountain area.”", "كشافات بعيدة تتحرك على الجبل وسط الثلج", "واسعة، أمل بعيد", "نغمة دافية قصيرة", ""),
 (193.0, "You move closer. Please. You turn up the volume, but the signal disappears.", "يحضن الراديو تقريبا ويرفع الصوت، اللمبة تضعف", "قريبة جدا على العيون واللمبة", "الإشارة تموت", ""),
 (197.4, "No! You hit the radio. Nothing. The batteries are dying.", "يضرب الراديو مرتين، اللمبة تطفى", "قطعات سريعة", "ضربتين", ""),
 (200.7, "You check your phone. Still no signal.", "الجوال: بطارية 3٪ وبدون إشارة", "من فوق كتفه", "", ""),
 (203.3, "You are completely cut off.", "الكوخ من فوق نقطة ضو وحيدة وسط السواد", "ترتفع لفوق بعيد", "الموسيقى تفرغ", "تعتيم"),
]),
("بعد ١٢ ساعة: السقف", "ليل، الكوخ معتم، الثلج ثقيل فوق السقف", "بطاقة 12:00:00", [
 (205.4, "Twelve hours later, a loud cracking sound comes from above. Crack.", "نايم جالس، عيونه تفتح على الكسرة", "من السقف تنزل له", "كسرة خشب على الكلمة", "بطاقة الوقت"),
 (211.6, "You look up.", "يرفع راسه وغبار ينزل على وجهه", "من فوق على وجهه", "غبار", ""),
 (213.0, "A section of the ceiling is bending under the weight of the snow.", "العارضة تنحني وشرخ يمشي عليها، ومقطع يبين وزن الثلج فوق", "تتبع الشرخ", "أنين خشب", ""),
 (216.0, "Then another crack.", "شرخ ثاني وثلج ينزل للأرض", "هزة وقريبة", "كسرة ثانية", ""),
 (217.2, "You grab your backpack and move away from the middle of the room.", "يخطف الشنطة ويتراجع للجدار، وثلج يطيح مكان ما كان", "ترجع معه", "سقوط ثلج", ""),
 (219.5, "The roof is under serious pressure. You need another shelter.", "يناظر السقف ثم يدور حوله، المصباح يمسح الغرفة", "تلف حوله", "توتر يطلع", ""),
 (222.4, "You search the cabin and find a small storage room with a stronger ceiling.", "يفتح باب صغير، الضو يكشف مخزن وعوارض سميكة", "من داخل المخزن على وجهه", "باب صغير", ""),
 (225.8, "You move your supplies inside.", "ينقل العلب والبطانية بسرعة", "ثلاث قطعات", "", ""),
]),
("آخر حطبة", "ضو برتقالي يضعف، ظلال طويلة", "العداد شغال", [
 (227.5, "Then you hear another sound. The fireplace.", "يوقف بباب المخزن ويلتفت، الضو على وجهه يخفت", "قريبة على الالتفاتة", "فحيح نار", ""),
 (230.7, "The flames are getting smaller. You rush back.", "النار تصغر، يركض وينزل على ركبه", "من ورا النار", "خطوات", ""),
 (233.2, "Only one piece of wood is left.", "حطبة وحدة على الأرض وظلها طويل", "قريبة منخفضة", "سكون", ""),
 (235.0, "You look at it. Then at the fire. Not yet.", "عيونه: الحطبة، النار، الحطبة. يده تقبض وترجع", "قريبة جدا على العيون", "نبض قلب", ""),
 (239.3, "You place the final log into the fireplace.", "يحط آخر حطبة بيدين ترجف", "من داخل الموقد", "حطبة تنحط", ""),
 (241.7, "The flames rise, but you know it won't last forever.", "النار ترتفع وتدفي وجهه، وعيونه ما ارتاحت", "ترجع ببطء", "طقطقة تخف", "النار تتلاشى للأسود"),
]),
("بعد ١٦ ساعة: النار انطفت", "أزرق غامق، دخان خفيف من الموقد، سكون تام", "بطاقة 08:00:00", [
 (245.2, "Sixteen hours later, you wake up suddenly.", "يفز من نومه على أرض المخزن", "قريبة، قطع على الشهقة", "شهقة", "بطاقة الوقت"),
 (248.4, "The cabin is almost silent. The fire has gone out.", "رماد وخيط دخان، والغرفة بيضا من الجليد", "تنزلق للموقد", "سكون، صوت الريح مكتوم", ""),
 (252.4, "Your breath is visible in the air.", "نفَسه يطلع سحابة تغطي وجهه", "قريبة", "نفس", ""),
 (254.6, "You grab your jacket and put on every warm layer you have.", "يلف وشاح ويلبس قفازات ويقفل الجاكيت", "ثلاث قطعات", "قماش", ""),
 (258.3, "Your hands are shaking.", "يدينه ترجف قدام وجهه", "من عينه", "رجفة موسيقية", ""),
 (259.9, "You check the radio. Dead. You try your phone one last time. Nothing.", "يضغط الراديو، ثم الجوال يطفى بيده والضو يروح عن وجهه. العداد يتسارع هنا من 08:00 إلى 01:00", "قطعتين ثم سكون", "نغمة إطفاء", "تلاشي يبين مرور الوقت"),
]),
("صوت المحرك", "ظلام، آخر ضو من المصباح اليدوي", "01:00:00 ونازل", [
 (265.8, "Then, a strange sound comes from outside. An engine.", "يرفع راسه ببطء", "تقرب ببطء شديد", "محرك بعيد مكتوم", ""),
 (271.4, "You freeze. Was that real?", "متجمد، بس عيونه تتحرك", "ثابتة تماما", "يختفي المحرك", ""),
 (273.5, "You move toward the window. You wipe away the frost.", "يزحف للشباك ويمسح دايرة بالجليد", "من برا الزجاج، وجهه يظهر بالدايرة", "مسح جليد", ""),
 (278.0, "Nothing. Just darkness and snow.", "الدايرة ما فيها إلا سواد وثلج", "من عينه هو", "ريح", ""),
 (282.1, "But then you hear it again. An engine. Closer this time.", "عيونه تفتح، ضو خفيف يمر على السقف", "تلف حوله", "المحرك أقرب", ""),
 (287.3, "You grab your flashlight. You need to get their attention.", "يخطف المصباح والشنطة ويركض", "تتبع سريع", "الموسيقى تنطلق", ""),
 (290.6, "But the front door is buried.", "يفتح الباب ويلقى جدار ثلج كامل", "تصدم بالجدار الأبيض", "ضربة مكتومة", ""),
 (292.5, "You rush to the back of the cabin.", "يلف ويركض بين الأثاث المقلوب", "تركض وراه", "خطوات", ""),
 (294.5, "The snow is packed against the door, but there is a narrow opening.", "ضو أزرق رفيع من فتحة الباب الخلفي", "تقرب على الفتحة", "صفير", ""),
 (298.4, "You push. Harder and harder.", "كتفه على الباب، رجوله تزلق ويرجع يدفع", "قريبة تهتز مع كل دفعة", "ثلاث دفعات خشب", ""),
 (302.6, "Finally, it moves. Cold air rushes inside.", "الباب يتحرك شبر وينفجر الثلج للداخل", "من برا على وجهه", "ثلج ينهار", ""),
 (306.2, "You squeeze through the opening.", "يحشر جسمه ويسحب الشنطة وراه", "متوسطة ضيقة", "قماش يحتك", ""),
]),
("النجاة", "غابة سودا، ثلج كثيف، ضو المصباح ثم كشافات سيارة الإنقاذ الدافية", "الدقايق الأخيرة", [
 (308.1, "The snow reaches your knees.", "يغوص لركبه ويسحب رجوله", "منخفضة على الثلج", "خطوات ثقيلة", ""),
 (310.1, "You switch on your flashlight. You wave it toward the forest.", "الشعاع يقطع الثلج يمين ويسار بين الأشجار", "من وراه، الشعاع يقود العين", "ضغطة زر، ريح", ""),
 (314.4, "There. Two lights, moving through the storm.", "يوقف، نقطتين ضو تتحرك بين الأشجار", "من فوق كتفه، تقرب عليهم", "محرك واضح", ""),
 (318.2, "A rescue vehicle.", "سيارة إنقاذ برتقالية بجنازير تشق الثلج", "جانبية معها", "محرك وجنازير", ""),
 (320.0, "You wave both arms. Come on, see me.", "يلوح بكل قوته، الشعاع يرقص بالسما", "قريبة ثم واسعة يبان صغره", "الموسيقى تتصاعد", ""),
 (323.4, "The lights suddenly stop. You keep waving.", "الضو يوقف، وهو ما يوقف", "ثابتة بعيدة", "المحرك يهدا، نبض قلب", ""),
 (327.0, "Then one light turns toward you.", "كشاف يلف ببطء لين يغمر الشاشة", "من عينه، وهج", "نغمة وحدة ترتفع", ""),
 (329.2, "They've seen you.", "وجهه مضوي بالكامل، حواجبه تلين", "قريبة على وجهه", "الأمل يدخل", ""),
 (331.4, "You hear a door open. Someone is shouting.", "ظل شخصين ينزلون قدام الكشاف", "ضد الضو", "باب سيارة، نداء بعيد", ""),
 (334.5, "You can't understand the words, but they're coming toward you.", "الظلين يركضون ويكبرون، والصورة تتشوش أطرافها", "بطيئة", "الأصوات مكتومة", ""),
 (338.1, "You take one step forward. Then another.", "خطوة، ثم ثانية، على الكلمة", "على مستوى رجوله", "خطوتين", ""),
 (341.1, "Your legs are barely moving.", "ركبه تنثني", "قريبة على رجوله ثم وجهه", "النبض يبطى", ""),
 (343.1, "And suddenly, you fall into the snow.", "يطيح بحركة بطيئة، المصباح يفلت", "تطيح معه على جنبها", "كل الأصوات تنسحب", "بياض"),
 (346.6, "The rescuers reach you. They pull you up and wrap you in a warm blanket.", "يدين تمسكه وترفعه، بطانية تلتف على كتوفه", "من عينه ثم متوسطة", "الصوت يرجع دافي", "من البياض"),
 (351.7, "You're safe. Finally,", "منقذ يسنده للسيارة وضوها الدافي، يغمض عيونه", "تلف ببطء حولهم", "ذروة الموسيقى", ""),
]),
("الخاتمة", "أول ضو الفجر، الثلج يهدا", "00:00:00", [
 (354.8, "24 hours. That's how long you survived.", "العداد يوصل 00:00:00 ويوقف", "العداد على لقطة الفجر", "آخر دقة ساعة", ""),
 (358.2, "Inside one of the worst blizzards imaginable.", "الغابة كلها بيضا والعاصفة تبتعد", "واسعة ترتفع", "ريح بعيدة", ""),
 (361.1, "You look back at the cabin. Almost completely buried.", "من داخل السيارة يلتفت، بس المدخنة والسقف باينين", "من عينه عبر الزجاج", "محرك هادي", ""),
 (365.0, "And you realize something. The cabin wasn't your biggest problem.", "وجهه والبطانية عليه، ضو الفجر على نص وجهه", "قريبة تقرب", "بيانو هادي", ""),
 (368.5, "The cold wasn't your biggest problem.", "يناظر يدينه، الرجفة وقفت", "قريبة على اليدين", "", ""),
 (370.8, "It was thinking you had more time than you actually did.", "رجعة سريعة: الجوال، الحطب، آخر حطبة، وعداد 24:00", "أربع قطعات سريعة", "دقات ساعة", ""),
 (374.4, "Would you survive 24 hours in a deadly blizzard?", "يناظر الكاميرا مباشرة", "تقرب على عيونه", "سكون", ""),
 (377.7, "Subscribe to Last One Alive.", "زر الاشتراك مرة وحدة بصورة القناة", "الشخصية يمين والزر يسار", "", ""),
 (381.6, "Every disaster has one survivor.", "واقف لحاله على قمة ثلج، وتحتها الجملة واسم القناة", "واسعة ثابتة، نفس نهاية الحلقة الأولى", "ضربة أخيرة", "تلاشي للأسود داخل آخر ثانية"),
]),
]
SHORTS = [
 dict(file="Short_01_Blizzard_Coming.mp4", hook="The storm is coming. And you're running out of time.", hook_src="موجودة بالتعليق نفسه من أول ثانية",
  title="24 Hours Until the Worst Blizzard in Decades #shorts", segs=[(0.0,17.25,"العاصفة، الكوخ، الأشجار تنحني، الثلج على الزجاج"),(26.72,42.45,"تحذير الطقس، الدوامة، عداد 24:00، كلمة Now")],
  end="يوقف على كلمة Now وهو ينطلق", card="لقطة الكوخ والعاصفة تبلع الغابة، والبطاقة فوق بالسما",
  desc="A deadly blizzard is less than an hour away. You're alone in a cabin with no signal and 24 hours to survive.\nWhat would you do first?\n\nWatch the full story in the linked video.", tags="#shorts #blizzard #survival #stickman #animation #whatwouldyoudo #storm #lastonealive"),
 dict(file="Short_02_Trapped_In_Cabin.mp4", hook="The snow is burying your door. And the roof is about to collapse.", hook_src="مو موجودة بالتسجيل، تنكتب على الشاشة أول ٣ ثواني",
  title="Trapped in a Cabin… and the Roof Is Cracking #shorts", segs=[(154.65,160.6,"الثلج يدفن الباب"),(180.4,184.9,"الحطب والأكل والموية تخلص"),(207.4,216.05,"الكسرة والسقف ينحني"),(219.55,221.1,"السقف تحت ضغط"),(230.7,239.2,"النار تصغر وآخر حطبة")],
  end="يوقف على Not yet وما نعرف وش قرر", card="النار الضعيفة تحت، والبطاقة فوق على الجدار",
  desc="The door is buried. The roof is cracking. And there's only one piece of wood left for the fire.\nWould you burn it now, or wait?\n\nWatch the full story in the linked video.", tags="#shorts #survival #trapped #blizzard #stickman #animation #whatwouldyoudo #lastonealive"),
 dict(file="Short_03_Last_Rescue.mp4", hook="You hear an engine outside. But can you get out in time?", hook_src="مو موجودة بالتسجيل، تنكتب على الشاشة أول ٣ ثواني",
  title="Rescue Is Right Outside. Can You Get Out? #shorts", segs=[(270.1,272.4,"محرك! يتجمد"),(282.3,286.9,"الصوت أقرب"),(290.6,294.2,"الباب الأمامي مدفون، يركض للخلفي"),(298.4,307.95,"يدفع الباب ويحشر نفسه للخارج"),(314.8,319.75,"الضوين وسيارة الإنقاذ"),(320.2,323.1,"يلوح بيدينه"),(329.3,330.4,"شافوه"),(346.7,350.05,"المنقذين يوصلون والبطانية"),(351.75,352.8,"You're safe")],
  end="يوقف على You're safe", card="سيارة الإنقاذ من بعيد وسط الثلج، والبطاقة فوق بالسما",
  desc="An engine. Outside. But the front door is buried in snow, and they don't know you're here.\nThis is your last chance to be seen.\n\nWatch the full story in the linked video.", tags="#shorts #rescue #survival #blizzard #stickman #animation #emotional #lastonealive"),
]
CARD = 3.5


def flat():
    a = [s for sc in S for s in sc[3]]
    return [(s[0], a[i + 1][0] if i + 1 < len(a) else END_AUDIO + TAIL) + s[1:] for i, s in enumerate(a)]


def ts(t, d=1):
    m = int(t // 60); return f'{m}:{t - 60 * m:04.1f}'


def scenes_of(a, b): return [i + 1 for i, s in enumerate(flat()) if s[1] > a + .05 and s[0] < b - .05]


def page():
    e = html.escape; n = 0; F = flat(); o = []
    en = lambda x: f'<bdi dir="ltr" lang="en">{e(x)}</bdi>'
    for k, (t, env, cd, sh) in enumerate(S):
        o.append(f'<section><h3>{k + 1}. {e(t)}</h3><p class="env">{e(env)}<br>العداد: {e(cd)}</p>')
        for _ in sh:
            a, b, nar, act, cam, snd, tr = F[n]; n += 1
            o.append(f'<article><div class="hd"><b>#{n}</b><bdi dir="ltr">{ts(a)} – {ts(b)}</bdi></div><p class="nar" dir="ltr" lang="en">{e(nar)}</p><p>{e(act)}</p>'
                     f'<p class="m"><b>الكاميرا:</b> {e(cam)}</p>' + (f'<p class="m"><b>الصوت:</b> {e(snd)}</p>' if snd else '') + (f'<p class="m"><b>الانتقال:</b> {e(tr)}</p>' if tr else '') + '</article>')
        o.append('</section>')
    q = []
    for i, s in enumerate(SHORTS):
        acc = 0; rows = ''
        for a, b, d in s['segs']:
            rows += f'<tr><td><bdi dir="ltr">{ts(acc)}</bdi></td><td><bdi dir="ltr">{ts(a)} – {ts(b)}</bdi></td><td>{"، ".join("#%d" % x for x in scenes_of(a, b))}</td><td>{e(d)}</td></tr>'; acc += b - a
        rows += f'<tr><td><bdi dir="ltr">{ts(acc)}</bdi></td><td colspan="2">بطاقة القناة، {CARD} ث</td><td>{e(s["card"])}</td></tr>'
        q.append(f'<section><h3>{i + 1}. <bdi dir="ltr">{s["file"]}</bdi></h3><p class="nar" dir="ltr" lang="en">{e(s["hook"])}</p><p>جملة الافتتاح: {e(s["hook_src"])}.<br>المدة: {acc + CARD:.1f} ثانية. النهاية: {e(s["end"])}.</p>'
                 f'<div class="tw"><table><tr><th>بالشورت</th><th>بالحلقة</th><th>اللقطات</th><th>المشهد</th></tr>{rows}</table></div>'
                 f'<div class="pub" dir="ltr" lang="en"><b>{e(s["title"])}</b><p>{e(s["desc"]).replace(chr(10), "<br>")}</p><p>{e(s["tags"])}</p></div></section>')
    return TEMPLATE.replace('@@N@@', str(n)).replace('@@SHOTS@@', ''.join(o)).replace('@@SHORTS@@', ''.join(q))


TEMPLATE = '''<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>خطة الحلقة الثانية</title><style>
:root{--bg:#f6f7f4;--fg:#1c211b;--mut:#5b6356;--ln:#d5dacd;--ac:#55662a;--card:#fff}
@media(prefers-color-scheme:dark){:root{--bg:#14171a;--fg:#e9ece4;--mut:#a3ab9b;--ln:#30363a;--ac:#b9cc62;--card:#1b1f23}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.75 "Noto Naskh Arabic","Geeza Pro","Segoe UI",Tahoma,sans-serif}
main{max-width:820px;margin:auto;padding:28px 18px 70px}h1{font-size:30px;line-height:1.35;margin:0 0 6px}h2{font-size:24px;margin:52px 0 10px;padding-top:18px;border-top:2px solid var(--ac)}h3{font-size:20px;margin:36px 0 4px;color:var(--ac)}
p{margin:4px 0}.env,.m{color:var(--mut);font-size:15px}.nar{font:600 17px/1.5 system-ui,sans-serif;text-align:left}
article{padding:14px 0;border-bottom:1px solid var(--ln)}.hd{display:flex;gap:14px;font-variant-numeric:tabular-nums;color:var(--mut);font-size:15px}.hd b{color:var(--ac)}
li{margin:8px 0}.tw{overflow-x:auto;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:15px}th,td{text-align:right;padding:8px;border-bottom:1px solid var(--ln);vertical-align:top}td:nth-child(2){white-space:nowrap}
.pub{background:var(--card);border:1px solid var(--ln);border-radius:8px;padding:14px;font:15px/1.6 system-ui,sans-serif;overflow-wrap:anywhere}
</style></head><body><main>
<h1>خطة الحلقة الثانية</h1><p class="nar" dir="ltr" lang="en">The Blizzard Is Coming. You Have 24 Hours to Survive.</p>
<p>@@N@@ لقطة على 6:25.04، نفس طول ملف الصوت بالضبط، والتلاشي داخل آخر لقطة. الصوت ينحط كما هو بدون أي قص أو تغيير. توقيت كل لقطة ماخوذ من الكلام نفسه.</p>
<h2>قرارات أحتاج رأيك فيها</h2><ol>
<li><b>الجاكيت:</b> الكلام يقول إنه يلبس جاكيت (1:04) ويلبس كل طبقة دافية (4:15). اقتراحي: الهودي الزيتي يبقى باين دايم، وفوقه جاكيت غامق مفتوح والقبعة مرفوعة مثل صورة القناة. بعد 16 ساعة يزيد وشاح وقفازات.</li>
<li><b>جمل الافتتاح للشورت الثاني والثالث:</b> ما هي موجودة بالتسجيل، وطلبت ما ينعاد توليد الصوت. اقتراحي: تنكتب كبيرة على الشاشة أول 3 ثواني والتعليق الأصلي شغال تحتها.</li>
<li><b>العداد:</b> الكلام يوقف عند 16 ساعة ثم يقول إن النجاة صارت بعد 24. اقتراحي: العداد يتسارع من 08:00 إلى 01:00 بين 4:20 و4:26، وبعدها ينزل لين يوصل صفر عند 5:55.</li></ol>
<h2>أسلوب الإخراج</h2><ul>
<li><b>الشخصية:</b> نفس الرسم المعتمد بالحلقة الأولى، بنفس الراس والنسب والهودي والشنطة والبنطلون والجزمة.</li>
<li><b>حركات جديدة تنبني:</b> مشي ضد الريح، غوص بالثلج، رجفة، نفَس ظاهر، شيل حطب، حفر بالمجرفة، دفع الباب بالكتف، زحف من فتحة، تلويح، طيحة، وقبعة وحبال ترفرف مع الريح.</li>
<li><b>مكان واحد ثابت:</b> خريطة وحدة للكوخ (الموقد يسار، الباب الأمامي يمين، الشباك بالنص، المخزن والباب الخلفي ورا) تمشي عليها كل اللقطات.</li>
<li><b>الثلج والريح:</b> ثلاث طبقات ثلج بعمق مختلف، وقوتها تزيد مع القصة، وتهدا عند الفجر.</li>
<li><b>الألوان:</b> رمادي بارد بالبداية، برتقالي حول النار، أزرق لما تنطفي، أبيض وذهبي بالنجاة.</li>
<li><b>الصوت:</b> الموسيقى والمؤثرات دايم أخفض من التعليق، وأقيسها قبل التسليم مثل الحلقة الأولى.</li></ul>
<h2>لقطات الحلقة</h2>@@SHOTS@@
<h2>خطة الشورتات الثلاثة</h2><p>1080×1920، المشهد يملا الشاشة كاملة، وكل لقطة لها كادر طولي خاص. كلام إنجليزي متزامن على كل كلمة. بطاقة القناة مرة وحدة بعد نهاية الكلام، بنفس تصميم شورتات الحلقة الأولى.</p>@@SHORTS@@
<h2>الملفات اللي أسلمها</h2><ul><li><bdi dir="ltr">Episode_02_Blizzard.mp4</bdi></li><li><bdi dir="ltr">Short_01_Blizzard_Coming.mp4</bdi></li><li><bdi dir="ltr">Short_02_Trapped_In_Cabin.mp4</bdi></li><li><bdi dir="ltr">Short_03_Last_Rescue.mp4</bdi></li><li>ملف العناوين والوصف والهاشتاقات والتوقيت ومصدر كل مشهد</li></ul>
</main></body></html>'''

if __name__ == '__main__':
    F = flat(); d = [b - a for a, b, *_ in F]
    print(len(F), 'shots; min %.1f max %.1f avg %.1f' % (min(d), max(d), sum(d) / len(d)), '>6s:', [(i + 1, round(x, 1)) for i, x in enumerate(d) if x > 6])
    assert all(x > 0 for x in d) and F[0][0] == 0
    for s in SHORTS: print(s['file'], round(sum(b - a for a, b, _ in s['segs']) + CARD, 1))
    if len(sys.argv) > 1: open(sys.argv[1], 'w').write(page())
