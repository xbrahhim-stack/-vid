# S01 — طلبات الرسومات (ChatGPT)

> المشهد: رين يمشي في الثلج من اليسار لليمين، ثم يتوقف ويلتفت للخلف. المدة 5.5 ث (0.0–5.5).
> المطلوب 10 رسمات:
> - الطلب A: ورقة مشي جانبية فيها 8 رسمات.
> - الطلب B: ورقة فيها رسمتا التوقف والالتفات.
>
> الخلفية المعتمدة S01_key لن تتغير. الرسومات على خلفية خضراء سادة، وأنا أضعها في المشهد.

## المراجع التي ترفقها مع الطلب

1. `art/S01/S01_key.png`: الصورة المعتمدة.
2. `art/S01/ref/S01_ren_design_ref.png`: رين مقصوص من الصورة المعتمدة ومكبّر على خلفية خضراء.
3. `art/S01/ref/S01_ren_in_scene.png`: رين في مكانه داخل المشهد.

## التصميم الذي يجب أن يبقى كما هو (من الصورة المعتمدة)

- شعر أسود قصير مشعث، وبشرة فاتحة. وضعيته جانبية ووجهه لليمين.
- عباءة كحلية داكنة بقبعة منسدلة على الظهر، أطرافها ممزقة ومسننة، وتطير للخلف (لليسار).
- سترة كحلية بطول الورك، وحزام بني بإبزيم ذهبي، وحمّالة جلدية بنية قطرية على الصدر.
- بنطال كحلي داكن، وحذاء بني قصير.
- الإضاءة: ضوء قمر أزرق بارد، ونفس درجات الألوان.

---

## الطلب A — دورة المشي الجانبية (8 رسمات)

**أرسل هذا النص لـ ChatGPT مع المراجع الثلاثة:**

```
Use the attached approved artwork as the exact character reference. This is Ren from the approved shot S01_key — keep his design 100% identical: short messy black hair, pale skin, dark navy hooded cloak worn with the hood down on his back, the cloak's bottom and back edges torn into jagged ragged strips, a hip-length dark navy tunic, a brown leather belt with a small gold buckle, a thin brown leather strap running diagonally across his chest, dark navy trousers, short brown boots. Same anime art style, same line weight, same cold blue moonlight colouring and shading as the reference. Do not add, remove or redesign anything (no new accessories, no visible sword, no colour changes).

Create a WALK CYCLE SPRITE SHEET of exactly 8 frames, in strict side view (profile), Ren walking toward the RIGHT side of the image, exactly like his pose in the reference.

Layout:
- Canvas 1536x1024, landscape.
- 2 rows x 4 columns, 8 equal cells (384x512 each). Frames 1-4 in the top row left to right, frames 5-8 in the bottom row left to right.
- Ren at exactly the same size in every frame: about 300 px tall from the top of his hair to the soles of his boots.
- In every cell, the boots stand on the same invisible ground line, about 40 px above the bottom of the cell, and his body is horizontally centred the same way in every cell.
- Nothing may cross into a neighbouring cell. The cloak must fit inside its own cell.
- No grid lines, no numbers, no text, no ground, no shadow, no snow, no footprints.
- Background: one flat, solid, pure chroma green (#00FF00), completely uniform, no gradient, no texture, no green reflected on the character.

Motion: a slow, heavy, tired walk against a cold wind, head slightly lowered, back a little hunched. Standard 8-drawing walk cycle:
1. CONTACT — front (far) leg reaching forward, heel touching the ground; rear (near) leg straight behind on its toes.
2. DOWN — weight drops onto the front foot, knee bends, body at its lowest point.
3. PASSING — the rear leg swings forward past the standing leg, foot just above the ground, body rising.
4. UP — the standing leg pushes off on its toes, body at its highest point, the swinging leg reaching forward.
5. CONTACT — same as frame 1 but with the legs swapped (the other leg is now in front).
6. DOWN — same as frame 2 with the legs swapped.
7. PASSING — same as frame 3 with the legs swapped.
8. UP — same as frame 4 with the legs swapped; frame 8 must flow back smoothly into frame 1.

The near hand stays close to the belt and swings only slightly, opposite to the legs. The far arm is hidden behind the body and cloak.
The cloak streams backward (to the left) in the wind in every frame. Its length and silhouette stay the same family in all 8 frames, with the jagged ends rippling gradually from frame to frame so the 8 frames form one smooth loop.
The hair moves very slightly with the wind. The head stays at the same angle in all 8 frames, rising and falling only with the body.
```

### ما سأراجعه قبل الاعتماد

- [ ] التصميم مطابق للمرجع: الشعر، العباءة الممزقة، الحزام والإبزيم، الحمّالة القطرية، الحذاء البني، الألوان.
- [ ] 8 رسمات بالترتيب الصحيح، والساقان تتبادلان بين الرسمة 1 والرسمة 5.
- [ ] الحجم ثابت، وخط الأرض واحد في كل الخلايا (أقيسه آلياً).
- [ ] العباءة لا تخرج من خليتها، ولا يوجد ظل ولا أرض.
- [ ] الخلفية خضراء سادة قابلة للقص النظيف.
- [ ] الحلقة سلسة: من الرسمة 8 إلى الرسمة 1 بدون قفزة.

---

## الطلب B — التوقف والالتفات (رسمتان)

> **لا ترسل هذا الطلب إلا بعد اعتماد ورقة المشي.** ترفق معه ورقة المشي المعتمدة مرجعاً للحجم والتصميم، لأن الرسمتين يجب أن تتطابقا معها.

```
Use the attached approved walk-cycle sheet and the approved artwork as the exact character reference. Keep Ren 100% identical: same design, same size, same art style, same cold blue moonlight colouring, same cloak with jagged torn edges.

Create 2 frames side by side on a 1536x1024 canvas: 2 equal cells, 768x1024 each. Ren must be EXACTLY the same size as in the walk sheet (about 300 px tall), with the boots on the same ground line in both cells (about 40 px above the bottom), facing RIGHT, side view.
Background: flat, solid, pure chroma green (#00FF00). No grid lines, text, ground, shadow or snow.

Frame A — STOP: Ren has just stopped walking. Both boots are planted on the ground, one slightly ahead of the other, body upright, weight settling. From the momentum the cloak swings forward slightly around his legs, and its jagged ends lift and curl; the wind still pulls it back to the left.

Frame B — LOOK BACK: the same standing pose and the same feet position as Frame A, but Ren turns his head and upper shoulders to look back over his shoulder, toward the LEFT (the direction he came from), as if he heard a voice behind him. We now see about a three-quarter view of his face: a serious, distant, slightly sad expression, eyes looking back to the left. His lower body and boots do not move. The cloak blows back to the left in the wind.
```

### ما سأراجعه

- [ ] الحجم وخط الأرض مطابقان لورقة المشي (أقيسه آلياً).
- [ ] القدمان في نفس المكان في الرسمتين A وB، لأن التحريك بينهما يجب ألا يحرك القدم.
- [ ] الوجه في B مطابق لوجه رين (الشعر وملامح الوجه).

---

## كيف ستُستخدم في التحريك (بعد اعتمادك)

| الزمن | الرسومات | الإيقاع |
|---|---|---|
| 0.0–3.6 | walk_01 … walk_08، حوالي 3.6 دورة | كل رسمة 3 إطارات، فالدورة ثانية واحدة |
| 3.6–3.9 | stop | — |
| 3.9–4.6 | stop إلى lookback، يتوسطهما التفات الرأس بتدوير الجزء العلوي بين الرسمتين | — |
| 4.6–5.5 | lookback ثابت، مع شعر وعباءة يتحركان | الثلج يبدأ بالتحول لجمر |

- **القدم الثابتة:** في رسمات الملامسة والنزول تبقى القدم الحاملة ثابتة على الأرض. التقدم يحسب من طول الخطوة في الرسمة نفسها، فلا ينزلق.
- **آثار الأقدام:** يُطبع أثر في الثلج عند كل ملامسة (الرسمتان 1 و5)، بنفس شكل الآثار الموجودة أصلاً في الخلفية المعتمدة خلفه. ومعه نفخة ثلج وبخار نفَس كل خطوتين.
- **رين الثابت في الصورة المعتمدة:** يُزال من المشهد (الطبقة النظيفة S01_plate جاهزة)، ويحل محله رين المتحرك بنفس الحجم ونفس الإضاءة.
