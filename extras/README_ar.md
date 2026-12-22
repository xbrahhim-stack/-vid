# أدوات إضافية (منفصلة عن محرك ستيك مان)

| الأداة | وش تسوي | الرخصة | وين |
|---|---|---|---|
| OpenMontage | نظام إنتاج فيديو كامل بالوكيل (سكربت، صور، صوت، مونتاج) | AGPL-3.0 | مجلد منفصل `../OpenMontage` (ما ينحط داخل المشروع عشان الرخصة) |
| GSAP | مكتبة حركة للنصوص والإنفوجرافيك (عبر HyperFrames) | رخصة GSAP المجانية | `extras/gsap_title_ar` مثال عنوان عربي |
| motion-skills | مهارات تصميم الحركة لـ Claude (توقيت، إنفوجرافيك، رسوم بيانية، شرح) | MIT | `.claude/skills` تنحمل تلقائياً |

التثبيت في أي جلسة جديدة: `bash extras/install_extras.sh`

تجربة GSAP: `cd extras/gsap_title_ar && npx hyperframes render -o out.mp4`
