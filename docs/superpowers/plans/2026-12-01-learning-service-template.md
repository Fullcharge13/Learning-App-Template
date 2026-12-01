# Learning Service Template 작업 계획

> **에이전트 작업자용:** 필수 하위 스킬: superpowers:subagent-driven-development(추천) 또는 superpowers:executing-plans로 작업을 하나씩 진행한다. 단계는 체크박스(`- [ ]`)로 추적한다.

**목표:** 회사 자료(채용공고·매뉴얼·도움말)를 Claude가 JSON 레슨 팩으로 바꾸면, 지원자가 휴대폰에서 면접·고객 문의 답하기를 연습하는 학습 앱이 나오는 GitHub 템플릿 저장소를 만든다.

**구조:** 리아와 파이썬(`/home/claude/refs/Learning-Python`, 아래 「RP」)의 순수 함수 부품을 옮겨 이름·문구를 일반화하고, 회사 팩 불러오기·회사별 진도·말해 보기·복습·장 단위 잠금을 새로 넣는다. 화면은 RP의 `src/ui/` 구성을 따르되 카드 전용 흐름은 사나다 일본어(`/home/claude/refs/Learning-Japanese`, 「LJ」)를 참고한다. 배포는 `build.py`(esbuild)로 HTML 한 장 + 장별 JSON + 서비스 작업자.

**기술:** 바닐라 JS(ES 모듈), esbuild, node --test, Python 3(빌드·점검기), pytest, Playwright(Chromium).

**설계:** `docs/superpowers/specs/2026-12-01-learning-service-template-design.md`

## 전역 제약

- 서버·API 키·AI 없음. GitHub Pages 정적 배포.
- 대상 브라우저: es2022, safari16 (RP `build.py`의 `TARGET`과 같음). 휴대폰 우선, 오프라인, 홈 화면 추가.
- 타자 입력 없는 카드 전용 흐름. 문제 종류는 정확히 `choice`, `blank`, `order`, `truefalse`, `match`, `best`, `speak`.
- 모든 카드·문제에 `src`(출처) 필수. 출처 id는 `pack.json`의 `sources`에 있어야 한다.
- 레슨 데이터는 JSON(`data/packs/<slug>/pack.json`, `chN.json`).
- 저장: localStorage 한 칸, 열쇠 `<app.config.json의 id>.save`, `saveVer` 1부터.
- 1장만 필수. 1장을 끝내면 모든 장이 열리고, 장 안에서는 순서대로 연다.
- 복습: "일부만" → 1일 뒤, "못 했어요" → 1일 뒤와 3일 뒤, "다 말했어요" 연속 2번이면 졸업.
- 고객 문의 `speak` 모범 답안은 4단계(공감 → 확인 → 안내 → 마무리) 배열.
- 화면 문구 한국어 기본 + 영어(`i18n`). 레슨 내용은 번역하지 않는다.
- 리아·유키·두억이·파이썬·일본어·SQL 흔적(이름, 저장 열쇠 `ria-`, 문구)을 남기지 않는다.
- 템플릿에 들어가는 회사는 가상의 `example-co`뿐. `inbox/`는 `.gitignore`.
- 상점·의상·재화(바이트)·캐릭터·놀이 공간·코드 실행 없음.
- 커밋은 작업 브랜치에서만. 사용자 규칙: 커밋·푸시 전에 사용자 승인(선택 창)을 받는다.

## 검토 초점

1. **같은 레슨 id를 쓰는 두 회사** (둘 다 `"1-1"`): 한 회사에서 끝낸 레슨이 다른 회사에서 끝난 것으로 보이면 안 된다 → 작업 3 시험 `progress is separated per pack with same lesson ids`.
2. **저장에 남은 회사가 빌드에서 사라짐** (예시 회사 자동 제외, 팩 삭제): 앱이 멈추지 않고 회사 고르기(회사 1개면 그 회사)로 간다. 진도 칸은 보관 → 작업 3 `missing current pack falls back to first available`.
3. **다시 변환해서 레슨·문제가 바뀜**: 복습 목록이 없는 레슨이나 범위 밖 문제 번호를 가리키면 조용히 버린다 → 작업 5 `stale review entries are dropped`.
4. **팩 글에 HTML 기호** (`<b>`, `<img onerror=…>`): 글로만 보이고 실행되지 않는다 → 작업 8 브라우저 시험 `pack text with html is shown as text`.
5. **장 파일이 없거나 망가짐**: 그 장만 「불러오지 못했어요」로 보이고 다른 장은 된다 → 작업 6 `broken chapter file yields error chapter only`.

---

## 파일 구조

```
app.config.json          앱 id·이름·소개·색·아이콘 글자·기본 언어·keepExample
CLAUDE.md                변환 안내서 (작업 10)
README.md, README.en.md  (작업 10)
.gitignore               node_modules, dist, inbox/
package.json             devDependencies: esbuild만
requirements-dev.txt     pytest, playwright, Pillow
data/packs/example-co/   pack.json, ch1~ch5.json (작업 2)
src/
  core/   today.js rules.js levels.js shuffle.js josa.js i18n.js sound.js   (작업 1)
  config.js                                                               (작업 1)
  pack/   schema.js packs.js curriculum.js newcontent.js                   (작업 2, 6)
  save/   save.js persist.js importsave.js                                 (작업 3)
  lesson/ lessonflow.js session.js review.js                               (작업 4, 5)
  reward/ finish.js quests.js badges.js                                    (작업 7)
  ui/     dom.js nav.js chooser.js home.js lesson.js items.js speak.js
          sourceview.js review.js done.js settings.js installsheet.js theme.js  (작업 8)
  app.js index.html style.css i18n/en.json
tools/check_pack.py, tools/dev.py, tools/icon.py
build.py, sw.js
tests/unit/*.test.js, tests/check_pack_test.py, tests/build_test.py, tests/browser_test.py
docs/develop.md
```

---

### Task 1: 저장소 뼈대와 공통 순수 부품

**파일:**
- 생성: `package.json`, `requirements-dev.txt`, `.gitignore`, `app.config.json`, `src/config.js`, `src/core/{today,rules,levels,shuffle,josa,i18n,sound}.js`
- 시험: `tests/unit/{config,rules,levels,shuffle,i18n}.test.js`, `tests/unit/branding.test.js`

**인터페이스:**
- 사용: 없음
- 제공:
  - `config.js`: `loadConfig(raw: object) -> {id, name, tagline, color, iconText, lang: "ko"|"en", keepExample: boolean}` (빠진 칸은 기본값, `id`는 `/^[a-z0-9-]{2,40}$/` 아니면 `"learning-app"`), `saveKey(cfg) -> "<id>.save"`, `themeKey(cfg) -> "<id>.theme"`
  - `core/today.js`: RP와 같음 — `localDate(d)`, `daysSince(iso, now)`
  - `core/rules.js`: RP에서 `DAILY_GOALS=[10,20,30]`, `MILESTONES=[7,30,100]`, `isDate`, `nextDay`, `goalFor`, `settleGoal`, `rollDay`, `addDailyXp`, `applyMilestones`, `earnXp`, `lessonReward`, `reviewReward`를 옮긴다. `FREEZE_PRICE`·`FREEZE_MAX`와 재화 계산은 뺀다
  - `core/levels.js`: `LEVEL_MAX=30`, `LEVEL_BASE=30`, `LEVEL_STEP=10`, `xpForLevel`, `levelOf`, `levelProgress`, `levelTitle`, `newLevels`, `cleanLevels`. 선물(`GIFT_*`, `WELCOME_*`, `levelGift`, `welcomeGift`)은 뺀다
  - `core/shuffle.js`: `shuffleChoices(options, answer, seed) -> {options, answer}`, `shuffleOrder(lines, seed)`, `newSeed()`
  - `core/josa.js`, `core/sound.js`(`createSound(isOn)`): RP 그대로
  - `core/i18n.js`: RP API 그대로(`t`, `tk`, `tx`, `setLang`, `usePack`, `normLang`, `LANGS`)

- [ ] **1단계: 실패하는 시험 쓰기.** RP `tests/unit/`의 rules·levels·shuffle·i18n 시험 중 남는 함수에 해당하는 것을 옮기고, 새로 쓴다:
  - `config.test.js`: `loadConfig({})`가 `{id:"learning-app", lang:"ko", keepExample:false}`를 포함. `loadConfig({id:"Bad Id!"}).id === "learning-app"`. `saveKey(loadConfig({id:"prep"})) === "prep.save"`
  - `branding.test.js`: `src/` 아래 모든 파일에 `/ria|리아|유키|두억|pyodide|python/i`가 없다(파일 이름과 내용)
- [ ] **2단계: 실행해서 실패 확인.** `npm test` → 모듈 없음으로 실패
- [ ] **3단계: 부품을 옮기고 다듬기.** RP `src/`에서 위 파일을 `src/core/`로 복사하고, import 경로·주석·문구의 RP 흔적을 지운다. `config.js`는 새로 쓴다. `app.config.json`은 `{"id":"interview-prep","name":"면접 준비 노트","tagline":"회사 자료로 면접과 고객 응대를 연습해요","color":"#3b6ef5","iconText":"면","lang":"ko","keepExample":false}`
- [ ] **4단계: 통과 확인.** `npm install && npm test` → 모두 통과
- [ ] **5단계: 커밋** `chore: 저장소 뼈대와 공통 부품`

### Task 2: 팩 형식, 점검기, 예시 회사

**파일:**
- 생성: `src/pack/schema.js`, `tools/check_pack.py`, `data/packs/example-co/{pack.json,ch1.json…ch5.json}`
- 시험: `tests/unit/schema.test.js`, `tests/check_pack_test.py`

**인터페이스:**
- 제공:
  - `ITEM_TYPES = ["choice","blank","order","truefalse","match","best","speak"]`
  - `itemErrors(item, sourceIds: Set<string>) -> string[]` (JS, 앱이 불러올 때 망가진 문제를 건너뛰는 데 씀)
  - `check_pack.py <slug>` 종료 코드 0/1, 표준출력에 `오류 N · 경고 M`과 레슨별 목록. 함수 `check_pack(path) -> Report(errors: list[str], warnings: list[str])`
- 막는 것(오류)과 경고는 설계 6-6 그대로. 추가: `speak.mode`가 `"interview"|"customer"`가 아님, `customer` 모드인데 `model`이 길이 4 배열이 아님, `blank.text`에 `___`가 정확히 1개가 아님, `match.pairs` 2~5쌍 밖, `pack.json`의 `id`가 폴더 이름과 다름, `"example": true`가 `example-co` 아닌 팩에 있음

- [ ] **1단계: 실패하는 시험 쓰기.** `check_pack_test.py`: 규칙마다 최소 팩을 tmp에 만들어 오류 문구에 핵심어가 있는지(`answer`, `src`, `keys`, `mode`, `___`, `pairs`, `중복`, `장 파일`) 확인. 정답 번호가 모두 0인 레슨 → 오류. 문제 5개 레슨 → 경고만. `schema.test.js`: 같은 경우를 `itemErrors`로.
- [ ] **2단계: 실패 확인.** `python3 -m pytest tests/check_pack_test.py -q`, `npm test`
- [ ] **3단계: `schema.js`와 `check_pack.py` 구현.** RP `tests/content.py`의 레슨별 보고 방식을 따른다.
- [ ] **4단계: 예시 회사 팩 쓰기.** 가상의 구독형 SaaS 「예시컴퍼니」(직무: 고객지원 매니저). 출처 4개(가상 채용공고, 가상 매뉴얼, 가상 도움말 2개). 설계 6-3의 다섯 장, 장마다 레슨 2개, 레슨마다 문제 6~8개. 일곱 문제 종류를 모두 한 번 이상, 장마다 `speak` 2개 이상, 5장은 `speak`·`best`만. `"example": true`.
- [ ] **5단계: 통과 확인.** 시험 모두 통과, `python3 tools/check_pack.py example-co` → `오류 0`
- [ ] **6단계: 커밋** `feat: 팩 형식·점검기·예시 회사`

### Task 3: 회사별 저장

**파일:**
- 생성: `src/save/{save,persist,importsave}.js` (RP에서 옮겨 다듬음)
- 시험: `tests/unit/save.test.js`, `tests/unit/importsave.test.js`

**인터페이스:**
- 사용: `core/levels.js`의 `newLevels/cleanLevels`, `core/rules.js`의 `isDate/DAILY_GOALS`, `config.js`의 `saveKey`
- 제공:
  - `SAVE_VER = 1`
  - `newSave() -> {saveVer, xp, levels, streak, quests, badges, stats, settings:{sound,dailyGoal,lang,langChosen}, currentPack: string|null, packs: {}}`
  - `newPackProgress() -> {completed_lessons: [], current_lesson: null, review: [], weak_concepts: {}, seen_updates: {}}`
  - `packProgress(save, packId) -> PackProgress` (없으면 만들어 넣고 돌려줌)
  - `pickPack(save, availableIds: string[]) -> string|null` — `currentPack`이 목록에 있으면 그것, 없고 목록이 1개면 그것, 아니면 `null`(회사 고르기)
  - `migrate(raw) -> Save`, `load(storage, key)`, `loadEx(storage, key) -> {save, broken}`, `store(storage, save, key)` — RP와 같은 망가진 저장 보관(`.broken`, 최대 5칸)
  - `checkImport(raw) -> {ok, save|reason}`, `importCompare(current, next)`
- `packs`의 열쇠가 `__proto__`·`constructor`·`prototype`이면 버린다(RP의 `BAD_KEYS`).

- [ ] **1단계: 실패하는 시험 쓰기.**
  - `progress is separated per pack with same lesson ids`: A 회사에서 `"1-1"` 끝냄 → `packProgress(save,"b").completed_lessons`는 `[]`
  - `missing current pack falls back to first available`: `currentPack:"gone"`, 목록 `["a"]` → `"a"`. 목록 `["a","b"]` → `null`. `save.packs.gone`은 남아 있음
  - `migrate` 망가진 값(숫자 대신 글자, `packs`가 배열) → 기본값으로 고침. `__proto__` 열쇠 버림
  - RP `save.test.js`·`importsave.test.js`의 망가진 저장 보관·가져오기 검사 시험을 옮김
- [ ] **2단계: 실패 확인.** `npm test`
- [ ] **3단계: 구현.** RP `save.js`에서 의상·재화·텃밭·지킴이·프로젝트·데코·매일 도전·환영 선물 칸과 알림을 빼고 `packs` 구조를 넣는다.
- [ ] **4단계: 통과 확인.** `npm test`
- [ ] **5단계: 커밋** `feat: 회사별 진도 저장`

### Task 4: 레슨 흐름과 말해 보기 단계

**파일:**
- 생성: `src/lesson/lessonflow.js`, `src/lesson/session.js`
- 시험: `tests/unit/lessonflow.test.js`, `tests/unit/session.test.js`

**인터페이스:**
- 제공:
  - `MAX_ATTEMPTS = 3`
  - `startFlow(lesson) -> FlowState`. 단계 순서: `"cards" → "items" → "retry" → "speak" → "done"`. `speak` 문제는 `items`에서 빼서 `speak` 단계로 모은다. RP의 `check` 단계와 `write` 처리는 없앤다.
  - `current(s) -> {phase, index?, card?, item?}`, `nextCard(s)`, `answer(s, correct: boolean)` (고르기 문제), `rateSpeak(s, rating: "full"|"partial"|"none")` (말해 보기)
  - `summary(s) -> {perfect, firstTryCount, gaveUp: number[], speakRatings: {[index]: rating}}`
  - `session.js`: `newSession(lesson)`, `mark(S, index, concept, outcome)`, `finishInfo(S, lesson) -> {lessonId, perfect, weak: string[], speakRatings}`. `write*`, `logSubmit` 없음.
- 말해 보기 평가는 맞고 틀림이 아니므로 `perfect`에 영향을 주지 않는다.

- [ ] **1단계: 실패하는 시험 쓰기.** `cards → items → speak → done` 순서, 틀린 문제는 retry로 최대 3번, `speak`만 있는 레슨(모의 면접)은 `cards → speak → done`, 카드 없는 레슨은 `items`부터, `rateSpeak`가 `speak` 단계 밖에서 불리면 상태 그대로, `summary().speakRatings`에 평가가 문제 번호로 모임.
- [ ] **2단계: 실패 확인.**
- [ ] **3단계: 구현.** RP `lessonflow.js`·`session.js`를 바탕으로.
- [ ] **4단계: 통과 확인.**
- [ ] **5단계: 커밋** `feat: 레슨 흐름과 말해 보기 단계`

### Task 5: 복습 목록

**파일:**
- 생성: `src/lesson/review.js`
- 시험: `tests/unit/review.test.js`

**인터페이스:**
- 사용: `core/today.js`의 `localDate`, `core/rules.js`의 `nextDay`
- 제공:
  - 항목 모양 `{lessonId, index, due: "YYYY-MM-DD", step: number, streak: number}`
  - `applyRating(queue, {lessonId, index}, rating, today) -> queue` (새 배열)
  - `dueToday(queue, today) -> Entry[]` (`due <= today`)
  - `pruneReview(queue, lessonsById: Map<string, {items}>) -> queue` — 없는 레슨, 범위 밖 번호, 그 자리가 `speak`가 아닌 항목을 버림
- 규칙: `"partial"` → 오늘+1일. `"none"` → 오늘+1일, 그 복습을 마친 뒤 다시 +3일(`step`으로 구분). `"full"` → `streak+1`, `streak`가 2가 되면 목록에서 뺌, 아니면 오늘+3일. `partial`·`none`은 `streak`를 0으로.

- [ ] **1단계: 실패하는 시험 쓰기.** 위 규칙 각각 날짜까지(`2026-12-01` 기준 `2026-12-02`, `2026-12-04`). 같은 카드를 두 번 넣으면 하나로 합쳐짐. `stale review entries are dropped`: 레슨이 사라짐, `index`가 문제 수 이상, 그 자리가 `choice`로 바뀜 → 세 경우 모두 버림.
- [ ] **2단계: 실패 확인.**
- [ ] **3단계: 구현.**
- [ ] **4단계: 통과 확인.**
- [ ] **5단계: 커밋** `feat: 말해 보기 복습 목록`

### Task 6: 팩 불러오기, 장 단위 잠금, 새 내용 점

**파일:**
- 생성: `src/pack/{packs,curriculum,newcontent}.js`
- 시험: `tests/unit/{packs,curriculum,newcontent}.test.js`

**인터페이스:**
- 사용: `schema.js`의 `itemErrors`
- 제공:
  - `packIndex(raw) -> [{id, name, role, summary, example, version, sources, chapters:[{id,title,file,lessons:[stub]}]}]` (배포판: `window.APP_PACK_INDEX`, 개발판: `tools/dev.py`가 같은 모양을 줌)
  - `loadChapter(fetchJson, pack, chapterId) -> {ok:true, chapter} | {ok:false, error}` — 망가진 문제는 `itemErrors`로 걸러 빼고 개수를 `skipped`에 남김
  - `curriculum({chapters, completed, currentId, seenUpdates}) -> chapters with lesson status "done"|"current"|"open"|"locked"`. 규칙: 1장은 순서대로. 1장의 모든 레슨이 끝나면 2장 이후 각 장의 첫 레슨이 열리고, 장 안은 앞 레슨을 끝내야 다음.
  - `nextLesson(chapters, completed) -> lessonId|null` — 열린 장 중 가장 앞 장의 첫 미완료 레슨
  - `newcontent.js`: `UPDATED_RE = /^\d{4}-\d{2}-\d{2}$/`(날짜), `hasNewContent(stub, progress)`, `markSeen(progress, lesson)`. 처음 보는 레슨(완료 안 함)에는 점을 띄우지 않는다(RP와 같음).

- [ ] **1단계: 실패하는 시험 쓰기.** 1장 미완료면 2장 모두 `locked`, 1장 완료면 2·3·4·5장 첫 레슨 `open`, 3장 1레슨 끝내야 3장 2레슨 열림, `nextLesson`이 1장 완료 뒤 2장 첫 레슨, 끝낸 레슨의 `updated`가 본 날짜보다 새로우면 점. `broken chapter file yields error chapter only`: `fetchJson`이 한 장에서 던지면 그 장만 `ok:false`.
- [ ] **2단계: 실패 확인.**
- [ ] **3단계: 구현.** RP `curriculum.js`, `newcontent.js`, `lessondata.js`(장 따로 불러오기)를 바탕으로. 심화 레슨·UPCOMING은 없앤다.
- [ ] **4단계: 통과 확인.**
- [ ] **5단계: 커밋** `feat: 팩 불러오기와 장 단위 잠금`

### Task 7: 보상 (레슨 끝 처리, 퀘스트, 배지)

**파일:**
- 생성: `src/reward/{finish,quests,badges}.js`
- 시험: `tests/unit/{finish,quests,badges}.test.js`

**인터페이스:**
- 사용: 작업 1 `rules.js`(`earnXp`, `lessonReward`, `reviewReward`), 작업 3 `packProgress`, 작업 5 `applyRating`
- 제공:
  - `finishLesson(save, packId, info, now) -> {save, gained:{xp, level?, badges[]}}` — 완료 표시, XP, 연속 기록, 퀘스트 진행, 배지, `info.speakRatings`를 복습 목록에 반영
  - `finishReview(save, packId, ratings, now)` — 복습 화면 끝 처리, `reviewReward()` XP
  - `quests.js`: `pickQuests(today, save)`, `ensureQuests(save, today)`, `tick(save, event, today, amount)`. 퀘스트 이벤트는 `"lesson" | "perfect" | "speak_full" | "review" | "xp"`. 상자는 XP 보상(재화 없음).
  - `badges.js`: `RULES`, `checkBadges(save, ctx)`. 배지 8개: 첫 레슨, 첫 완벽, 1장 완료, 첫 말해 보기 "다 말했어요", 복습 10장, 연속 7일, 한 회사 모든 레슨 완료, 두 번째 회사 시작.

- [ ] **1단계: 실패하는 시험 쓰기.** 레슨 끝 → 해당 회사 진도만 바뀜, XP 증가, `"none"` 평가가 복습 목록에 들어감, 배지 조건 각각, 퀘스트 날짜가 바뀌면 새로 뽑힘.
- [ ] **2단계: 실패 확인.**
- [ ] **3단계: 구현.** RP `finish.js`·`quests.js`·`badges.js`에서 재화·텃밭·상점 연결을 뺀다.
- [ ] **4단계: 통과 확인.**
- [ ] **5단계: 커밋** `feat: 레슨 보상·퀘스트·배지`

### Task 8: 화면

**파일:**
- 생성: `src/app.js`, `src/index.html`, `src/style.css`, `src/i18n/en.json`, `src/ui/{dom,nav,chooser,home,lesson,items,speak,sourceview,review,done,settings,installsheet,theme}.js`, `tools/dev.py`
- 시험: `tests/browser_test.py` (Playwright, Chromium, 360×780과 iPhone 기기 설정)

**인터페이스:**
- 사용: 작업 1~7의 모든 제공 함수
- 제공: `tools/dev.py` → `http://127.0.0.1:8765/` 에서 `data/packs/*`를 읽어 개발판을 띄움(빌드 없이)
- 화면 규칙:
  - 모든 팩 글은 `textContent`로 넣는다(`innerHTML` 금지, `dom.js`의 `el(tag, attrs, ...children)`만 씀)
  - 회사 고르기: 회사 카드(이름·직무·한 줄 소개, 예시면 「예시」 표시). `pickPack`이 `null`일 때와 홈의 회사 칩에서
  - 홈: 지금 할 레슨, 오늘 복습 N장, 하루 목표·연속 기록, 퀘스트 3개, 장·레슨 목록(잠금·새 내용 점)
  - 레슨: 설명 카드(출처 줄) → 문제(종류별 `items.js`) → 해설 + 「근거 보기」(`sourceview.js`: 자료 이름·위치·웹 주소) → 말해 보기(`speak.js`, 설계 6-3 그림대로: 앞면 질문, 「답 보기」, 뒷면 모범 답안·핵심 3개·근거·평가 단추 3개. 고객 모드는 4단계에 「공감」「확인」「안내」「마무리」 꼬리표)
  - 설정: 언어(한/영), 화면(시스템·밝게·어둡게), 소리, 하루 목표, 저장 내보내기/가져오기, 판 번호
  - RP `src/ui/`의 `home`, `lesson`, `done`, `settings`, `installsheet`, `nav`, `dom`을 바탕으로, 카드 배치는 LJ `src/` 레슨 화면을 참고

- [ ] **1단계: 실패하는 브라우저 시험 쓰기.** 개발 서버를 띄우고:
  - `full path`: 예시 회사 → 1장 1레슨 끝까지(정답 고르기는 데이터에서 정답을 읽어 누름) → 레슨 끝 화면 XP → 홈에 1-2 「지금」
  - `speak flow`: 말해 보기 카드 「답 보기」 → 핵심 3개 보임 → 「못 했어요」 → 다음 날로 시계를 옮기면 홈에 「오늘 복습 1장」
  - `two packs chooser`: 가상 팩 둘을 넣으면 회사 고르기가 나오고, A에서 끝낸 레슨이 B에서 미완료
  - `pack text with html is shown as text`: 문제 글이 `<img src=x onerror=window.__x=1>` 인 팩 → 화면에 글 그대로, `window.__x` 없음
  - `no horizontal overflow`: 360px 너비에서 모든 화면 `document.documentElement.scrollWidth <= 360`
  - `english ui`: 설정에서 English → 홈 문구가 영어, 레슨 내용은 그대로
  - 콘솔 오류 0
- [ ] **2단계: 실패 확인.** `python3 -m pytest tests/browser_test.py -q`
- [ ] **3단계: 화면 구현.**
- [ ] **4단계: 통과 확인.** 브라우저 시험과 `npm test` 모두 통과. 홈·레슨·말해 보기 앞뒤·설정 화면 캡처를 `docs/img/`에 저장
- [ ] **5단계: 커밋** `feat: 학습 화면`

### Task 9: 빌드, 오프라인, 예시 회사 자동 제외

**파일:**
- 생성: `build.py`, `sw.js`, `tools/icon.py`, `manifest.webmanifest`(빌드가 채움)
- 시험: `tests/build_test.py`

**인터페이스:**
- 사용: `app.config.json`, `data/packs/*`, `src/app.js`
- 제공: `python3 build.py [--out dist] [--packs-dir data/packs]` →
  - `dist/index.html`(외부 `<script src>` 없음, `window.APP_PACK_INDEX`와 `window.APP_CHAPTER_FILES` 포함)
  - `dist/packs/<slug>/chN-<sha256 앞 8자>.json`
  - `manifest.webmanifest`(이름·색은 설정에서), `icons/*.png`(`iconText` 글자 아이콘), `sw.js`(장 파일 모두 미리 받기)
  - 빌드 전에 모든 팩에 `check_pack`을 돌려 오류가 있으면 멈춘다
  - 예시가 아닌 팩이 하나라도 있고 `keepExample`이 거짓이면 `example: true` 팩을 결과물에서 뺀다
- RP `build.py`·`sw.js`를 바탕으로 Pyodide·작업자·영어 장 저장소 부분을 뺀다

- [ ] **1단계: 실패하는 시험 쓰기.** 외부 스크립트 없음, 장 파일 이름이 내용 지문으로 정해짐(같은 내용 → 같은 이름), 예시만 있을 때는 예시 포함/실제 팩 추가 시 제외/`keepExample:true`면 포함, 점검기 오류가 있는 팩이면 종료 코드 1, 브라우저로 열고 오프라인 새로고침 후 레슨 열기 성공.
- [ ] **2단계: 실패 확인.** `python3 -m pytest tests/build_test.py -q`
- [ ] **3단계: 구현.**
- [ ] **4단계: 통과 확인.**
- [ ] **5단계: 커밋** `feat: 빌드와 오프라인`

### Task 10: 변환 안내서와 문서, 처음 보는 사람 점검

**파일:**
- 생성: `CLAUDE.md`, `README.md`, `README.en.md`, `docs/develop.md`, `LICENSE`(MIT), `inbox/README.md`(폴더 설명만 git에 올림, 나머지는 `.gitignore`)

**인터페이스:**
- 사용: 작업 2의 팩 형식과 `check_pack.py`, 작업 9의 `build.py`
- `CLAUDE.md` 내용은 설계 6-5의 8개 규칙 그대로 + 팩 형식 요약표 + 「변환 대화 순서」(채용공고 확인 → 자료 목록 → 장 계획 확인 → 레슨 쓰기 → 점검기·시험 → 결과 보고)
- `README.md`: 템플릿 쓰기(「Use this template」) → 자료 넣기 → Claude에게 부탁하는 말 예시 → 미리 보기(`tools/dev.py`) → 공개(GitHub Pages) → 「올린 자료의 책임은 각 사용자에게, 매뉴얼 문장을 길게 옮기지 말 것」 안내 → 앱 이름·색 바꾸기

- [ ] **1단계: 문서 쓰기.**
- [ ] **2단계: 처음 보는 사람 점검.** 새 하위 에이전트에게 README와 CLAUDE.md만 주고, `inbox/second-co/`에 넣은 가상 회사 자료(짧은 가상 채용공고·매뉴얼 마크다운)를 팩으로 바꾸게 한다. 기준: 점검기 `오류 0`, `npm test`·`build_test.py` 통과, 결과 팩의 모든 사실이 가상 자료에 있음. 막힌 곳은 문서에 반영하고, 점검용 팩은 지운다.
- [ ] **3단계: 전체 확인.** `npm test`, `python3 -m pytest tests -q`, `python3 tools/check_pack.py example-co` 실행 결과를 그대로 보고
- [ ] **4단계: 커밋** `docs: 변환 안내서와 README`
