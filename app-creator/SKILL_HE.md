---
name: app-creator
description: "Takes an App idea or an existing Next.js repo to a submission-ready App for the Skills IL Apps marketplace (agentskills.co.il/apps). Starts from skills-il/app-template, fills APP.md (legal_domain, rules, data, egress), agrees a design from a mockup, builds to the template rules (Hebrew RTL, demo mode, LegalNotice, DataLabel, rules.json), loops the App validator until it passes, deploys the demo-mode Live demo to Vercel, adds the tag ruleset the site requires, tags a release, runs a readiness check on the repo and the live demo, and captures the listing images at the form's sizes. Use when the user wants to build, redesign, fix, deploy or submit an App for agentskills.co.il/apps, or asks why the validator or the submit form refused it. Needs a shell agent with git, node, gh and a Vercel account. Do NOT use for publishing a skill or MCP server (skills-il-skill-creator), general Next.js or Vercel work, or reviewing Israeli UX bugs in an app (israeli-app-code-review)."
license: MIT
allowed-tools: Bash Read Write Edit
compatibility: "Shell agents only. The workflow clones repos, runs node and npm, calls the GitHub API with gh and deploys with Vercel, so chat-only hosts (Claude.ai, ChatGPT, Manus, Grok, Claude Desktop without a shell) and Gemini Spark cannot run it. scripts/check_ready.py needs Python 3; scripts/capture_listing_images.mjs uses the App's own Playwright."
---

# בונה אפליקציות לחנות של Skills IL

## בעיה

חנות האפליקציות של Skills IL מציגה אפליקציות ווב קטנות בעברית, והקוד שלהן נשאר בריפו של היוצר ב-GitHub. טופס ההגשה דוחה גרסה שה-manifest או ה-`rules.json` שלה נכשלים בבודק האפליקציות, שכתובת ההדגמה שלה היא לא דומיין של פרויקט ב-Vercel, או שבריפו שלה אין כלל שמונע להזיז את תגית הגרסה, והוא דורש לוגו ולפחות צילום מסך אחד לנייד ואחד למחשב. הבדיקות שרצות אחרי ההגשה צריכות לעבור לפני אישור. בכל אחד מהשלבים האלה יש כלל שקל לפספס: נקודתיים אחרי משתנה בתבנית טקסט נכשלים בבדיקת הכתובות, כלל שחוסם מחיקה של תגית אבל לא הזזה שלה לא מספיק, וכתובת של גרסת תצוגה מקדימה היא לא כתובת הדגמה. הסקיל לוקח את המשתמש מרעיון, או מריפו שהתחיל, עד אפליקציה מתויגת, בדוקה ומפורסמת, עם טופס הגשה מלא.

## מה צריך מהמשתמש

1. **האפליקציה.** משפט אחד על מה היא עושה ולמי, או נתיב או כתובת של ריפו קיים שנבנה מ-`skills-il/app-template`. אפליקציה שלא נבנתה מהתבנית נבנית מחדש עליה: מעבירים את הפיצ'רים לעותק נקי של התבנית, ולא מנסים להלביש את הכללים על הקוד הקיים.
2. **כלים וחשבונות.** Node 22 ומעלה, git, ה-CLI של GitHub מחובר (`gh auth status`), וחשבון Vercel (ה-CLI מחובר עם `vercel login`, או דרך הדשבורד). המשתמש צריך להיות אדמין של הריפו: רק אדמין יכול להגיש, ולהגדרת כלל ההגנה על התגיות צריך הרשאת אדמין (או תפקיד מותאם עם הרשאה לערוך את כללי הריפו).
3. **במה היא נוגעת.** האם היא מחשבת או מייעצת משהו בנושא מס, שכר, קצבאות, זכויות משפטיות, שווי נכס, בריאות, ביטוח או שכירות? איזה מידע אישי היא מבקשת, איפה הוא נשמר, ולאילו שירותים חיצוניים היא פונה? התשובות קובעות את `legal_domain`, `rules`, `data` ו-`egress` (שלב 2). שואלים רק את מה שהרעיון עוד לא עונה עליו.

הסוכן לא מתחבר ל-agentskills.co.il ולא מגיש את הטופס בשם המשתמש. השלב האחרון מוסר למשתמש חבילה מוכנה להדבקה.

## הוראות

### שלב 1: מתחילים מהתבנית

אפליקציה חדשה:

```bash
gh repo create <name> --template skills-il/app-template --public --clone
cd <name> && npm install
git clone https://github.com/skills-il/app-checks ../app-checks
```

ריפו קיים: משכפלים אותו ואת `skills-il/app-checks` זה לצד זה. קוראים את `AGENTS.md` של האפליקציה לפני שמשנים משהו: זה ספר הכללים שהבדיקות אוכפות, והוא עשוי להיות חדש יותר מהסקיל הזה. כשיש סתירה ביניהם, `AGENTS.md` קובע.

משאירים את הריפו ציבורי ואת קובץ ה-`LICENSE` ברישיון MIT: אפליקציות מוצגות רק תחת MIT. משתמשים באותו שם קצר לריפו ול-`name` ב-`APP.md` (אותיות קטנות ומקפים, עד 60 תווים), ומשאירים את ה-`.gitignore` של התבנית: הוא כבר מוציא את `.vercel/`, `.next/`, `node_modules/` ו-`.env*`.

### שלב 2: מחליטים על קובץ התיאור

ממלאים את `APP.md` לפי `references/manifest-decisions.md`: האם הרעיון בכלל מתאים לאפליקציה, `name` (קבוע אחרי שגרסה מאושרת, ולעולם לא תואר מקצועי מוגן), `legal_domain` ו-`rules`, `data`, `egress`, `demo.mode`. את `demo.url` משאירים על כתובת זמנית `https://<name>.vercel.app` עד שלב 6.

כבר עכשיו מחליטים איפה האפליקציה שומרת נתונים, לפי `references/storage.md`: בזיכרון, בדפדפן, או במסד נתונים (Supabase, אם אין סיבה לבחור אחרת). אנשים מריצים את האפליקציה בחשבונות שלהם, ולכן עם מסד נתונים מצרפים את הטבלאות, את הסקריפט שיוצר אותן בזמן ההעלאה, כניסה עם סיסמה, כללי גישה, ומדריך הקמה למי שלא כותב קוד.

אחר כך כותבים מחדש את `SPEC.md` (מטרה, משתמשים, התנהגות, נתונים, מצב הדגמה, מה לא בתחום) ואת `PROMPTS.md` (הפרומפטים שבונים ומשנים את האפליקציה, שמוצגים בדף שלה). מוסיפים הערות שייחודיות לאפליקציה בסוף `AGENTS.md`, ואת השאר משאירים.

### שלב 3: מסכמים על העיצוב, ואז בונים לפי הכללים

העיצוב של התבנית הוא זמני. אפליקציה שנשארת איתו נראית לא גמורה, גם אם כל הבדיקות עברו. לפני שכותבים את המסכים, עובדים לפי `references/design.md`:

1. כותבים תקציר בחמש שורות: מי פותח את האפליקציה, עם איזו שאלה אחת הוא מגיע, מה הוא עושה הכי הרבה, מאיזה חפץ בעולם שלו לוקחים את המראה, ומה הדבר האחד שיזכרו.
2. בוחרים צבעים (למצב בהיר ולמצב כהה), גופנים (מ-npm, עם אותיות בעברית) וסידור לטלפון ולמסך רחב.
3. מכינים סקיצה של המסך הראשי מחוץ לריפו, עם הטקסטים האמיתיים בעברית והנתונים לדוגמה. מצלמים אותה ברוחב 390 ו-1280 פיקסלים, מתקנים מה שלא נראה טוב, מראים למשתמש ומחכים לאישור. אם המשתמש ביקש להתקדם בלי שאלות, בוחרים ואומרים מה בחרנו.
4. בונים באותו מראה את כל הדפים והמצבים (ריק, שגיאה, מעבר למגבלה, כניסה, מצב כהה), ומסתכלים על צילום של כל אחד.

עכשיו מחליפים את מחלק החשבונות לדוגמה באפליקציה עצמה. כללי החובה מ-`AGENTS.md`, ואיפה סוכנים בדרך כלל טועים:

| כלל | איפה סוכנים טועים |
|---|---|
| `<html lang="he" dir="rtl">` ב-`app/layout.tsx` | מחליפים אותו במתג לאנגלית. עברית נשארת ברירת המחדל; אנגלית אפשר להוסיף בתוך הדף |
| CSS לוגי בלבד | `margin-left`, `left:`, `text-align: left`, ב-Tailwind `ml-`/`pl-`. משתמשים ב-`margin-inline-start`, `inset-inline-end`, `ms-`/`ps-` |
| מצב הדגמה | הנתונים לדוגמה מומצאים וישראליים (שמות, שקלים, ערים), הבאנר נשאר, ושום דבר לא נשמר או נשלח לשירות בתשלום כש-`DEMO_MODE` פעיל |
| `<LegalNotice>` (תחומים מוסדרים) | מציגים אותו מתחת לתוצאה, או מקטינים אותו בעיצוב. הוא בא מעל התוצאה, בגודל שהקומפוננטה קובעת |
| `rules.json` ו-`getRule()` | שיעור שנכתב ישירות בקוד "רק לעכשיו", או רשומה שנשארה ריקה בלי לפתוח את המקור. כל נתון שמשתנה לפי חוק או לפי שנה נקרא מ-`rules.json`, אחרי שפותחים עכשיו את הדף הרשמי שלו (המבנה ב-`references/manifest-decisions.md`) |
| `<DataLabel>` | המאפיינים שלו לא מתעדכנים כשפיצ'ר מוסיף שדה, ומפסיקים להתאים ל-`data` ב-`APP.md` |
| נתונים במסד נתונים | מסתפקים בזה שהמשתמש מחובר. ב-Supabase כל אחד יכול להירשם, ולכן כל כלל גישה בודק גם טבלת `members` שרק השרת מוסיף אליה |
| נגישות | שדות בלי `<label>`, כפתורי אייקון בלי שם, אזורי לחיצה קטנים מ-44px, ומשאירים את הסוגריים המרובעים ב-`app/accessibility/page.tsx` בלי פרטי איש קשר |
| בלי סודות | מפתח API בקוד, או קובץ `.env` שנכנס לריפו. ב-`deploy.env` כותבים רק שמות; הערכים נכנסים ל-Vercel |
| קובץ נעילה אחד | מוחקים את `package-lock.json`, מערבבים npm ו-pnpm, או מוסיפים חבילה בלי לעשות קומיט לקובץ הנעילה המעודכן (הבדיקות מתקינות עם `npm ci`, שנכשל כשהם לא תואמים) |
| מתג ההדגמה | קוראים אותו כ-`process.env[name]`: ‏Next.js מטמיע רק את `process.env.NEXT_PUBLIC_DEMO_MODE` כשהוא כתוב במפורש, אז משאירים את `lib/demo.ts` כמו שהוא |

כשמתקנים אפליקציה קיימת, מחזירים את הקבצים שהשתנו עצמם (`APP.md` המלא, הרכיב שנערך, `rules.json`, הדף עם `<LegalNotice>` מעל התוצאה), ולא תיאור של מה צריך לשנות.

מעדכנים את בדיקות ה-e2e ב-`e2e/` כך שיבדקו את האפליקציה הזאת, ומשאירים את הבדיקות של נגישות (axe), של כיווניות, של ה-CSP ושל כך שבמצב הדגמה שום דבר לא נשמר.

### שלב 4: מריצים את הבודק עד שהוא עובר

```bash
node ../app-checks/tools/app-validator.cjs . --local --json
```

מתקנים כל שגיאה לפי ה-`code` שלה בעזרת `references/validator-codes.md`, ומריצים שוב. חוזרים על זה עד שיוצאים בקוד 0. קוד 2 אומר שהבודק עצמו נכשל: זה אף פעם לא מעבר. מתקנים גם כל אזהרה שאפשר. אזהרות לא חוסמות אישור, אבל הסוקר קורא כל אחת לפני שהוא מחליט, אז מסבירים בהערות לסוקר כל אזהרה שנשארת.

אם `app-checks` שוכפל לפני זמן מה, מריצים קודם `git -C ../app-checks pull`: האתר בודק הגשות עם הגרסה העדכנית של הבודק.

### שלב 5: בונים ובודקים במצב הדגמה

```bash
NEXT_PUBLIC_DEMO_MODE=1 npm run build
npx playwright install chromium   # רק בפעם הראשונה; ב-Linux: npx playwright install --with-deps chromium
npm run test:e2e
```

שניהם חייבים לעבור. אחר כך עושים קומיט ומשחזרים את הבנייה שהאתר מריץ בהגשה: התקנה עם `npm ci --ignore-scripts` ו-`next build` בלי שום משתנה סביבה. הסקריפט בונה את הקומיט האחרון בתיקייה זמנית, כך שאף קובץ `.env`, משתנה של הטרמינל או `~/.npmrc` לא נכנסים, וה-`node_modules` וה-`.next` שלכם לא משתנים:

```bash
git add <files> && git commit -m "..."     # הסקריפט בונה את הקומיט האחרון, אז קודם עושים קומיט
bash <skill>/scripts/site_build.sh          # יציאה 0: הבנייה עברה; אחרת: יש שינויים בלי קומיט או שהבנייה נכשלה
```

אם זה נכשל כאן, זה ייכשל גם באתר: בדרך כלל חבילה שצריכה סקריפט התקנה, או קוד שמצפה למשתנה בזמן הבנייה. הבדיקות של האתר סורקות גם סודות ותלויות: כל ממצא של gitleaks נכשל (בכל מקום בריפו, כולל בדיקות ונתוני דוגמה; הערות `gitleaks:allow` וקובץ `.gitleaksignore` של האפליקציה לא נלקחים בחשבון), וכל ממצא critical ב-`npm audit` נכשל, וממצא high מסומן. לפני הדחיפה מריצים `npm audit`, ואם gitleaks מותקן גם `gitleaks dir . --config ../app-checks/tools/gitleaks.toml --ignore-gitleaks-allow`. אחר כך דוחפים. ה-workflow של התבנית ב-GitHub Actions מריץ את הבודק ואת אותן בדיקות בכל דחיפה ל-`main` ובכל pull request: פותחים את הריצה (`gh run list`, `gh run view --log-failed`) ומתקנים את מה שהיא מדווחת לפני שממשיכים.

### שלב 6: מעלים את ההדגמה החיה ל-Vercel

ההדגמה היא פרויקט Vercel שנבנה מהריפו הזה, עם `NEXT_PUBLIC_DEMO_MODE=1` בסביבת ה-**Production** שלו. מגדירים את המשתנה לפני ההעלאה הראשונה: ההעלאה הראשונה של פרויקט חדש היא תמיד לפרודקשן. עם ה-CLI (גרסה 64.6.0 ומעלה בשביל `--environment`), מתיקיית האפליקציה:

```bash
vercel link --yes --project <name>             # יוצרים או בוחרים פרויקט, עוד בלי להעלות
echo 1 | vercel env add NEXT_PUBLIC_DEMO_MODE --environment production
vercel --prod                                  # מ-main, בקומיט שאותו מתייגים
```

או מייבאים את הריפו בדשבורד של Vercel, ומוסיפים את המשתנה ל-Production במסך הייבוא, בחלק של Environment Variables, לפני שלוחצים Deploy. לא משתמשים ב-`vercel deploy --temporary`: העלאה זמנית שאף אחד לא תבע פגה, והדף באתר נשאר בלי הדגמה.

ואז:

1. מוצאים את דומיין הפרודקשן של הפרויקט בדשבורד של Vercel (Domains): `https://<project>.vercel.app`. ‏Vercel מציג גם כתובת פרודקשן שנוצרת אוטומטית, `https://<project>-<scope>.vercel.app`, וכתובות לכל העלאה עם hash או `-git-`. הן מתאימות לתבנית של `demo.url` או נראות כמוה, אבל בפרויקט חדש הן מוגנות ב-Vercel Authentication, וה-iframe של האתר לא יכול לטעון אותן. שמות תחת `.vercel.app` ניתנים למי שמבקש ראשון: אם שם הפרויקט היה תפוס, הדומיין שונה משם הפרויקט, אז קוראים אותו מהדשבורד ולא מניחים.
2. משתני `NEXT_PUBLIC_` נכנסים לקוד בזמן הבנייה, והעלאות קיימות שומרות על הערכים הישנים. אם המשתנה נוסף או השתנה אחרי העלאה, מעלים שוב.
3. בודקים את הדומיין בלי להתחבר: `curl -sI https://<project>.vercel.app` צריך להחזיר `200`, לא `401` ולא הפניה ל-vercel.com. פותחים אותו בחלון פרטי: רואים את באנר ההדגמה ואת הנתונים לדוגמה. אם הוא מבקש להתחבר, רמת ההגנה מכסה גם את הפרודקשן ("All Deployments"); מחזירים אותה ל-Standard Protection בהגדרות, תחת Deployment Protection.
4. כותבים את הדומיין ב-`demo.url` ב-`APP.md`, מריצים שוב את הבודק, עושים קומיט ודוחפים.

ההדגמה מוצגת בתוך agentskills.co.il, אז משאירים את `headers()` של התבנית ב-`next.config.ts`: ה-`frame-ancestors` שלו מאפשר רק לאתר להציג את ההדגמה במסגרת.

### שלב 7: מגינים על תגיות הגרסה

האתר מקבל הגשה רק כשבריפו יש כלל (ruleset) פעיל לתגיות, שמכסה את `v*` ויש בו שלושת החוקים: Restrict deletions, ‏Block force pushes ו-Restrict updates (בלי האחרון עדיין אפשר להזיז תגית קדימה). יוצרים אותו עם הפקודה ב-`references/tag-ruleset.md` (או לפי השלבים בממשק שמופיעים שם), ומשאירים את רשימת החריגים ריקה: כל מי שברשימה יכול להזיז את התגית.

מפעילים גם את סריקת הסודות של GitHub בריפו (רק מי שמנהל את הריפו רואה ומשנה אותה). האתר קורא את ההגדרה דרך ה-GitHub App של Skills IL Apps, שמבקש לשם כך בלבד את ההרשאה "Secret scanning alerts: read". כש-GitHub שואל, מאשרים:

```bash
gh api -X PATCH repos/<owner>/<name> -f 'security_and_analysis[secret_scanning][status]=enabled'
gh api repos/<owner>/<name> --jq .security_and_analysis.secret_scanning.status   # enabled
```

### שלב 8: מתייגים גרסה

```bash
git tag -a v1.0.0 -m "v1.0.0"
git push origin main v1.0.0
```

שם תגית הוא `v` ואחריו 1 עד 63 תווים מתוך אותיות, ספרות, `.`, `_` ו-`-`. האתר נועל את האפליקציה על הקומיט שהתגית מצביעה עליו. **אף פעם לא מזיזים או מוחקים תגית אחרי שנדחפה**, גם לפני ההגשה וגם לא כדי לתקן שגיאת כתיב: אחרים אולי כבר משכו אותה, טופס ההגשה דוחה תגית שזזה אחרי שהוא קרא אותה, ואחרי אישור האפליקציה מושהית ברגע שהתגית המאושרת שלה זזה. תיקון הוא קומיט חדש ותגית חדשה (`v1.0.1`) שמגישים באותו טופס.

### שלב 9: בדיקת מוכנות

```bash
python3 <skill>/scripts/check_ready.py --app . --app-checks ../app-checks --tag v1.0.0
```

הבדיקה מריצה את הבודק בדיוק על הקומיט המתויג (לא על התיקייה המקומית, כך שקבצים שלא נכנסו לגיט ותיקיות בנייה מקומיות לא מסתירים בעיה), ומכסה את מה שהבודק לא רואה: שהבודק שהורץ תואם ל-hash שפורסם, שהתגית קיימת, נדחפה ומצביעה לאן שחשבתם, שהריפו ציבורי וברישיון MIT, שכלל התגיות עומד בבדיקה של האתר, ושההדגמה החיה מחזירה 200 בלי התחברות, אפשר להציג אותה במסגרת ב-agentskills.co.il, היא בעברית מימין לשמאל ומציגה את באנר ההדגמה של התבנית (כלומר נבנתה במצב הדגמה). קוד יציאה 0 אומר מוכן, 1 אומר לתקן כל FAIL, ו-2 אומר שמשהו לא נבדק (אף פעם לא מעבר). עם `--json` הפלט מתאים לקריאה של תוכנה.

### שלב 10: תמונות לדף וחבילת ההגשה

מצלמים את המסכים מההדגמה החיה, ומייצרים לוגו מ-SVG שמציירים (צורה פשוטה או אות על רקע בצבע אחד, בלי טקסט שלא ייקרא בגודל קטן):

שומרים את ה-SVG של הלוגו, את התמונות ואת `SUBMISSION.md` בתיקייה ליד האפליקציה, לא בתוכה, כדי שהריפו המתויג לא ישתנה:

```bash
node <skill>/scripts/capture_listing_images.mjs --url https://<label>.vercel.app --out ../<name>-listing --logo-svg ../<name>-listing/logo.svg
python3 <skill>/scripts/check_ready.py --app . --app-checks ../app-checks --tag v1.0.0 \
  --logo ../<name>-listing/logo.png --mobile ../<name>-listing/screenshot_mobile.png --desktop ../<name>-listing/screenshot_desktop.png
```

מצלמים את המסך הראשון של ההדגמה בלי לגעת בו: בדיקת ההדגמה השבועית טוענת אותו באותה צורה (1440x900, דפדפן נקי) ומשווה לצילום המסך למחשב, והבדל של יותר מ-15% מחליף באתר את ההדגמה בצילום. הבדיקה השבועית מציגה את הדף ב-Chromium על Linux, שהגופנים של המערכת בו שונים מ-macOS ומ-Windows, כך שצילום שנלקח במחשב אחר עלול כבר להיות שונה מעט (לא נמדד); שומרים על מסך ראשון פשוט, ומצלמים על Linux אם אפשר.

התמונות עולות דרך הטופס. בודקים שאין תואר מקצועי מוגן (עורך דין, רואה חשבון, שמאי, יועץ מס או השקעות, רופא, בעברית ובאנגלית) בשמות, בתיאורים, בלוגו ובצילומי המסך: הכלל של `name` חל על כולם. אחר כך כותבים `SUBMISSION.md` (המבנה בהמשך) ומוסרים אותו למשתמש, יחד עם השלבים שב-`references/submission.md`.

## פלט

קובץ `../<name>-listing/SUBMISSION.md`, מחוץ לריפו, שהמשתמש מדביק ממנו ל-agentskills.co.il/apps/submit:

```markdown
# Submission: <name>

Repository: https://github.com/<owner>/<name>
Tag: v1.0.0 (commit <sha>)
Live demo: https://<label>.vercel.app

## Listing
- Name (Hebrew, up to 80): ...
- Description (Hebrew, up to 2000): ...
- Name (English, optional): ...
- Description (English, optional): ...
- Category: <one Skills IL category slug>
- Video (optional, YouTube or Loom link): ...

## Images (../<name>-listing/)
- logo.png 512x512
- screenshot_mobile.png 780x1688
- screenshot_desktop.png 1440x900

## Reviewer notes (up to 2000)
<what the App does in one line; how to try it in the demo; any outside service and why it is
needed>

## Readiness
<the check_ready.py summary lines>
```

## דוגמאות

### דוגמה 1: אפליקציה חדשה בתחום כללי

המשתמש אומר: "תבנה לי אפליקציה שמכינה רשימת ציוד לטיול בארץ, לפי עונה ומספר ימים, ותעלה אותה ל-agentskills.co.il."

מה עושים:
1. בדיקה מקדימה: דף אינטראקטיבי עם תוצאה משלו, לא חישוב מכמה מספרים, ולכן אפליקציה.
2. `gh repo create trip-packing-list --template skills-il/app-template --public --clone`.
3. ב-`APP.md`: ‏`legal_domain: general`, `rules: none`, `data: {personal: [], stored_in: browser}` (מחוץ למצב הדגמה הרשימה נשמרת ב-localStorage; במצב הדגמה שום דבר לא נשמר), `egress: []`, `demo.mode: sample-data`.
4. בונים את מחולל הרשימה, הדגמה עם טיול של שלושה ימים בגליל באביב, ו-`<DataLabel personal={[]} storedIn="browser" />`.
5. הבודק: `egress_dynamic_host` על `` `${item.name}: ${item.qty}` `` בקומפוננטה שמציגה את הרשימה. משנים ל-`` `${item.name} (${item.qty})` ``. בהרצה השנייה: קוד 0.
6. העלאה, `demo.url: https://<project>.vercel.app` (כאן הפרויקט הוא `trip-packing-list`), כלל תגיות, `v1.0.0`, בדיקת מוכנות: READY.
7. מצלמים את התמונות, כותבים `SUBMISSION.md` ומוסרים למשתמש.

### דוגמה 2: אפליקציה בתחום מוסדר שהבודק דחה

המשתמש אומר: "בדף ההגשה כתוב שמחשבון הפיצויים שלי נכשל בבדיקות. תתקן."

מה עושים:
1. מריצים את הבודק. שגיאות: `manifest_invalid` (בתחום מוסדר `/rules` חייב להיות `file`, ולכן הטופס דוחה את ה-manifest מיד), `regulated_needs_rules` (ב-`APP.md` כתוב `legal_domain: employment` ו-`rules: none`) ו-`legal_notice_missing`. אזהרה: `undeclared_rules` על תקרת שכר חודשית שכתובה ישירות ב-`lib/calc.ts`.
2. משנים ל-`rules: file`. יוצרים `rules.json` עם התקרה, ה-`source_url` הרשמי שלה וה-`effective_from`, אחרי שקוראים אותה בדף המקור ולא מהזיכרון, וקוראים אותה בקוד עם `getRule()`.
3. מציגים `<LegalNotice>` מעל התוצאה: שהכלי לא מחליף עורך דין או איש מקצוע בתחום השכר, מה המקור של כל נתון, ומתי הוא נבדק.
4. הבודק: קוד 0 בלי אזהרות (האזהרה `undeclared_rules` נעלמת כשהנתון עובר ל-`rules.json`). בונים מחדש, מעלים מחדש ומתייגים `v1.0.1` (התגית `v1.0.0` שנדחתה נשארת כמו שהיא).
5. בדיקת מוכנות: READY. אומרים למשתמש להגיש שוב את הריפו עם התגית `v1.0.1`.

### דוגמה 3: בדיקת המוכנות נכשלת בהדגמה

‏`check_ready.py` מדפיס `[FAIL ] demo is public: ... answers 401 behind a Vercel login`. מכבים את Vercel Authentication לפרודקשן בהגדרות Deployment Protection של הפרויקט ומריצים שוב. שום דבר בריפו לא משתנה, אז התגית נשארת.

## משאבים מצורפים

| קובץ | מה הוא |
|---|---|
| `scripts/check_ready.py` | בדיקת מוכנות: ה-hash והתוצאה של הבודק, התגית, כלל התגיות, ריפו ציבורי ב-MIT, ההדגמה החיה (חומת התחברות, הצגה במסגרת, כיווניות, באנר), גדלי התמונות. קודי יציאה 0/1/2 |
| `scripts/site_build.sh` | בונה את הקומיט האחרון כמו שהאתר בונה (התקנה נקייה בלי סקריפטי התקנה, בלי משתני סביבה). קוד יציאה 0 או אחר |
| `scripts/capture_listing_images.mjs` | מצלם את המסך לנייד (780x1688) ולמחשב (1440x900) מההדגמה, ומייצר לוגו 512x512 מ-SVG, עם ה-Playwright של האפליקציה עצמה |
| `scripts/test_check_ready.py` | בדיקות יחידה לבדיקת המוכנות |
| `references/manifest-decisions.md` | אפליקציה או לא, `name`, `legal_domain` ו-`rules`, `data`, `egress`, `demo`, `deploy` |
| `references/design.md` | תקציר העיצוב, ממה להימנע, הסקיצה, המצבים שצריך לבנות ואיך בודקים אותם בעין |
| `references/storage.md` | זיכרון, דפדפן או מסד נתונים: איך בוחרים, ומה מצרפים לאפליקציה עם מסד נתונים |
| `references/validator-codes.md` | כל קוד שגיאה ואזהרה של הבודק, ואיך מתקנים |
| `references/tag-ruleset.md` | הכלל שהאתר דורש: פקודת `gh api` ושלבים בממשק |
| `references/submission.md` | השדות של טופס ההגשה, המגבלות שלהם ומה קורה אחרי ההגשה |
| `references/domain-checklist.md` | רשימת הכיסוי שלפיה הסקיל נבדק |

## קישורי עזר

| מקור | כתובת | מה לבדוק |
|---|---|---|
| תבנית האפליקציה | https://github.com/skills-il/app-template | `AGENTS.md`, הכללים העדכניים וסכמת קובץ התיאור |
| הבדיקות והבודק | https://github.com/skills-il/app-checks | `tools/app-validator.cjs`, `tools/SOURCE.md` |
| Fontsource | https://fontsource.org/docs/getting-started/install | שמות החבילות, וייבוא רק של המשקלים שבשימוש |
| ה-API של rulesets ב-GitHub | https://docs.github.com/en/rest/repos/rules | גוף הבקשה ל-`POST /repos/{owner}/{repo}/rulesets` |
| ‏`gh repo create` ב-GitHub CLI | https://cli.github.com/manual/gh_repo_create | `--template`, `--public`, `--clone` |
| משתני סביבה ב-Vercel | https://vercel.com/docs/environment-variables | הגדרה לפי סביבה, העלאה מחדש אחרי שינוי |
| הגנה על העלאות ב-Vercel | https://vercel.com/docs/deployment-protection | אילו העלאות Vercel Authentication מכסה |
| ‏GitHub: יצירת rulesets | https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository | השלבים בממשק לכלל תגיות, "Restrict deletions", "Block force pushes", "Restrict updates" |

## מלכודות נפוצות

- **בדיקות שעברו לא אומרות כלום על המראה.** סוכנים משאירים את הדף של התבנית, שמים כל דבר באותה מסגרת, ועוצרים כשהבדיקות ירוקות. מתחילים מחלק העיצוב בשלב 3, ופותחים את צילומי המסך לפני שאומרים שזה גמור.
- **תבנית טקסט שנפתחת במשתנה ואחריו נקודתיים נכשלת בבדיקת הכתובות.** `` `${a}: ${b}` `` בכל מקום בקוד (טקסט בממשק, שורת לוג, בדיקה) נקרא כ-`scheme:host` ונכשל ב-`egress_dynamic_host`. סוכנים כותבים את זה כל הזמן. כותבים `` `${a} (${b})` ``, או שמים את הנקודתיים ב-JSX.
- **כל מחרוזת `https://` נחשבת פנייה החוצה, גם בבדיקות ובקבועים.** רק `href` על `<a>`, `<area>` או `Link` מ-`next/link` פטור. קישור למקור בקומפוננטת פוטר שאינה אחת מאלה נספר.
- **כלל התארים חל גם על קובצי הסוכן של האפליקציה.** `AGENTS.md`, `PROMPTS.md` ו-`SPEC.md` הם חלק ממה שהסוקר קורא, לצד דף האפליקציה. לא כותבים בהם תואר מוגן, לא משתמשים בכלל במילים `יועץ`/`advisor` ו-`שמאות`/`appraisal` בשם האפליקציה, ועם `legal_domain: general` לא כותבים בהם שפה של מסמכים לרשויות או לבית משפט, או של בדיקת מה מגיע למשתמש: אם האפליקציה צריכה את זה, ה-`legal_domain` שלה לא `general`.
- **כתובת ההדגמה היא דומיין הפרודקשן של הפרויקט, `<project>.vercel.app`.** סוכנים מעתיקים את הכתובת ש-`vercel` מדפיס להעלאה (עם hash או `-git-main-`) או את `<project>-<scope>.vercel.app` שנוצרת אוטומטית. כולן עוברות את הסכמה, אבל הן מוגנות ב-Vercel Authentication, וההדגמה פשוט לא נטענת באתר.
- **‏`NEXT_PUBLIC_DEMO_MODE` נכנס לקוד בזמן הבנייה.** הגדרה שלו אחרי ההעלאה לא עושה כלום עד העלאה חוזרת, וההעלאה הראשונה של פרויקט חדש היא תמיד לפרודקשן. לכן `vercel` לפני `vercel env add` מעלה הדגמה שרצה כאפליקציה האמיתית ועלולה לפנות לשירות בתשלום.
- **לא מוסיפים לכלל התגיות את "Restrict creations".** זה חוסם את התגית הבאה של בעל הריפו עצמו. האתר צריך רק את שלושת החוקים האחרים.
- **ההדגמה עוקבת אחרי `main`.** כשהריפו מחובר ל-Vercel, כל דחיפה ל-`main` מעלה מחדש את ההדגמה. אחרי אישור, שינוי חזותי שנדחף לפני שהגרסה החדשה אושרה גורם לבדיקת ההדגמה השבועית (שמשווה לצילום המסך שאושר) להחליף את ההדגמה בצילום. מפתחים בבראנץ', וממזגים ל-`main` כשמתייגים ומגישים.
- **התוכנית החינמית Hobby של Vercel מיועדת לשימוש אישי ולא מסחרי** לפי התנאים של Vercel, ו-Vercel יכולה להסיר העלאות שלה. אם האפליקציה מסחרית, אומרים למשתמש לבדוק את התנאים והתוכניות של Vercel לפני שמעלים את ההדגמה ל-Hobby.
- **ההדגמה צריכה להיראות אותו דבר כל שבוע.** נתונים לדוגמה שנבנים מהתאריך של היום, ערכים אקראיים או אנימציה שעוד רצה אחרי שתי שניות גורמים להשוואה השבועית לסטות, והאתר מחליף את ההדגמה בצילום המסך. המסך הראשון של ההדגמה צריך להיות קבוע.
- **כלל שפג תוקפו שובר את הדף.** `getRule()` זורק שגיאה כשאין ב-`rules.json` רשומה שבתוקף באותו יום. כששיעור משתנה מוסיפים את הנתון החדש כרשומה נוספת עם אותו `key` ועם `effective_from` משלה, ומשאירים את הישנה, עם `effective_until` שהוא היום שלפני: `getRule()` בוחר את זו שבתוקף בתאריך. רשומה בלי `effective_until` פתוחה בלי סוף, אז ישנה שנשארת פתוחה חופפת לחדשה. התקופות של אותו `key` לא יכולות לחפוף, כששני הקצוות נספרים (הבודק דוחה חפיפה עם `rules_file_invalid`). מגישים את הגרסה החדשה לפני שה-`effective_until` הישן עובר.
- **‏`frame-ancestors` עובד רק ככותרת HTTP.** העברה של ה-CSP לתגית `<meta>` מבטלת אותו בשקט; משאירים את `headers()` של התבנית.
- **הזזה של תגית משהה את האפליקציה.** כש-Restrict updates בכלל, דחיפה של `v1.0.0` שהוזזה (`git tag -f`) נחסמת. בלעדיו, הזזה של תגית קדימה לקומיט מאוחר יותר היא fast-forward שעוברת, ואחרי אישור היא משהה את הדף. תמיד מתייגים גרסה חדשה.
- **כלל עם רק חלק משלושת החוקים לא מספיק.** כלל בלי Restrict updates, שהמסך של GitHub לא מסמן מראש, כלל שנשאר **Disabled** (המצב שבו כלל חדש מתחיל בממשק), או תבנית כמו `release-*`, כולם נכשלים בבדיקה של האתר.
- **‏`general` הוא לא דרך לעקוף את הבדיקה.** הגדרה של `general` לאפליקציה שמחשבת מס או שכר מעלה את האזהרה `general_looks_regulated`, והסוקר רואה אותה. הבדיקה המשפטית שהאתר מריץ רחבה יותר מהבודק: היא מסמנת מילים על הכנה של מסמכים ושליחה שלהם לרשויות, מספרי טפסים ושמות של מקצועות (רואה חשבון, פסיכולוג, תזונאי ועוד), ובאנגלית היא מוצאת את שם המקצוע גם בתוך מילה, כך ש-architecture נספר כ-architect. סימון כזה לא חוסם אישור, אבל הסוקר רואה בדיקה משפטית שנכשלה: כותבים מחדש מה שאפשר ומסבירים את השאר.

## פתרון תקלות

| תסמין | סיבה | תיקון |
|---|---|---|
| הבודק יוצא בקוד 2 | הבודק עצמו נכשל, לא האפליקציה. בדרך כלל נתיב שגוי לאפליקציה או ל-`tools/app-validator.cjs` | בודקים את שני הנתיבים וקוראים את stderr |
| ‏`check_ready.py`: הבודק לא תואם ל-hash | ערכו את השכפול של `app-checks` (בדיקת ה-hash לא מזהה שכפול ישן, אז מושכים בכל מקרה לפני כל הרצה) | משכפלים מחדש את `skills-il/app-checks` |
| ‏`check_ready.py`: `CERTIFICATE_VERIFY_FAILED` | ה-Python הזה לא מוצא תעודות CA כדי לבדוק את תעודת ה-TLS של האתר (קורה בחלק מההתקנות של Python ב-macOS; לא שוחזר בכל מחשב) | הסקריפט מנסה שוב עם `curl` לבד; אם גם curl לא קיים, מתקינים תעודות ל-Python הזה או משתמשים ב-Python אחר |
| ההדגמה מחזירה 404 | `demo.url` מצביע על פרויקט שלא קיים, או שההעלאה הראשונה לפרודקשן עוד לא הסתיימה | משווים את `demo.url` לדומיין שמופיע בפרויקט ב-Vercel |
| ההדגמה בלי באנר | מצב ההדגמה לא הוגדר ל-Production בזמן הבנייה | מוסיפים את המשתנה ל-Production ומעלים שוב |
| ‏`gh api` מחזיר 403 או 404 על rulesets | לא שוחזר; כנראה המשתמש המחובר לא אדמין של הריפו, `gh` מחובר לחשבון אחר, או שלטוקן אין הרשאה | `gh auth status`; יוצרים את הכלל בממשק (`references/tag-ruleset.md`), או מבקשים מבעל הריפו |
| בטופס: "This tag was already submitted. Push a new tag." | התגית הזאת כבר הוגשה; כל תגית מוגשת פעם אחת | עושים קומיט, מתייגים את הגרסה הבאה, דוחפים ומגישים אותה |
| בטופס: "The tag now points at a different commit" | התגית זזה אחרי שהטופס קרא אותה | לא מחזירים אותה בכוח; מתייגים גרסה חדשה ומגישים אותה |
| בטופס: "Another App already uses this name." | אפליקציה אחרת כבר תפסה את ה-`name` הזה | בוחרים `name` חדש ב-APP.md, עושים קומיט ומתייגים גרסה חדשה. השם הופך לכתובת של הדף ואי אפשר לשנות אותו אחרי אישור |
| הסוקר כותב שאי אפשר לאשר שסריקת הסודות פועלת, למרות שהיא פועלת | ה-GitHub App של Skills IL Apps הותקן לפני שביקש את ההרשאה "Secret scanning alerts: read", והעדכון לא אושר (`check_ready.py` לא רואה את זה) | ב-GitHub פותחים את רשימת ה-GitHub Apps שמותקנים אצל בעל הריפו, נכנסים ל-Skills IL Apps ומאשרים את בקשת ההרשאה שממתינה |
| טופס ההגשה מבקש להתקין GitHub App | ה-GitHub App של Skills IL Apps לא מותקן על הריפו | עוברים בקישור ההתקנה שבטופס, בוחרים רק את הריפו הזה ומגישים שוב |
