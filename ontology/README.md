# Онтология mining-proto · SHACL-контракт

Источник истины — `src/data/minechain.ts` (генерируется `scripts/gen_minechain.py`).
TTL-представление (TBox) собирается автоматически: `scripts/gen_ontology_ttl.py` → `ontology/mining.ttl`.

## Что проверяется

`scripts/validate_ontology.py` (pySHACL 0.40.2, rdflib 7.6.0):

1. **Структура** — id классов в snake_case, уникальность, допустимые 9 полос, концы связей существуют, нет дублей связей и петель, запрещён цикл `decision → approval → decision`.
2. **TBox по shapes.ttl** — у каждого класса есть название (@ru, 2–80), определение (@ru, 10–600), полоса из списка, ссылка на `mc:Layer_*`; у каждой связи ровно один источник/приёмник (IRI -> `owl:Class`), непустой предикат, нет петель.
3. **JORC/CRIRSCO правило запасов** — `Proven` только при наличии `derivedFrom` с категорией `Measured`; `Probable` — только от `Indicated` или `Measured`.
4. **Фикстуры** — `fixtures/reserves-ok.ttl` обязана проходить, `fixtures/reserves-bad.ttl` (Proven от Inferred) обязана отклоняться. Если негативный тест не сработал, валидатор падает.

## Инстансы (ABox)
- `scripts/gen_abox.py` собирает `ontology/abox.ttl` из демо-данных: 75 активов, 78 отказов, 50 нарядов, 75 ППР, 50 блоков, 47 ресурсов, 30 запасов, 1878 событий памяти с провенансом (18 685 триплетов).
- `ontology/shapes-instances.ttl` — SHACL-формы инстансов: контур/здоровье/КИО/критичность актива, код отказа и ссылка на актив, статусы нарядов и ППР, дата+источник+провенанс события, диапазон P80, Au/класс блока.
- `scripts/validate_abox.py` — генерирует ABox, валидирует и проверяет негативный тест (отказ без актива, событие без провенанса обязаны отклоняться).

## Запуск

```bash
python3 scripts/validate_ontology.py   # или: npm run verify:ontology
python3 scripts/validate_abox.py       # или: npm run verify:abox
npm run verify                        # SHACL + tsc --noEmit
```

Код возврата 1 при любом нарушении — пригодно для CI (`prebuild`/GitHub Actions).

## Файлы

- `mining.ttl` — TBox: 153 класса, 235 связей, 9 полос (генерируется).
- `shapes.ttl` — SHACL-формы `ClassShape`, `RelationShape`, `ReserveShape`, `ResourceShape`, `OntologyMetaShape`.
- `fixtures/reserves-ok.ttl`, `fixtures/reserves-bad.ttl` — позитивный и негативный тесты правила запасов.

## Границы

SHACL проверяет метаданные онтологии и правило категорий запасов на учебных инстансах. Реальные инстансы (блоки, активы, события памяти) в RDF пока не выгружаются — это следующий шаг связности (P0 №2).
