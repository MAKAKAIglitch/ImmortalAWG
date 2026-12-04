# ImmortalAmnezia

Проект для воспроизводимой сборки набора **нативных AmneziaWG IPK-пакетов** для ImmortalWrt 24.10.7. Проверенная целевая платформа — FriendlyElec NanoPi R3S (RK3566).

Главная цель — получить рабочий нативный туннель AmneziaWG на ядре целевого устройства и использовать его в **Steer через встроенные возможности Zapret Manager**. Совместимость с ABI важнее номера релиза и совпадения архитектуры.

## Проверенная целевая платформа

Пакеты проверены на следующей целевой конфигурации:

| Параметр | Значение |
|---|---|
| Устройство | FriendlyElec NanoPi R3S (RK3566) |
| Прошивка | ImmortalWrt 24.10.7 |
| Target / Subtarget | rockchip / armv8 |
| Архитектура пакетов | aarch64_generic |
| Ядро | 6.6.159 |
| Версия пакета `kernel` (значение `Depends`) | `6.6.159~23375d261da0c0e9da36857794905cf7-r1` |
| Каталог kmods feed (это НЕ значение `Depends`) | `6.6.159-1-23375d261da0c0e9da36857794905cf7` |

В OpenWrt/ImmortalWrt 24.10 есть два похожих, но разных формата: каталог kmods использует `6.6.159-1-<vermagic>`, а реальная зависимость IPK от виртуального пакета `kernel` формируется как `6.6.159~<vermagic>-r1`. Для указанного SDK ожидается `6.6.159~23375d261da0c0e9da36857794905cf7-r1`. Перед установкой это значение обязательно нужно сверить с `Version` из `opkg status kernel` на целевом устройстве. Нельзя считать совпадение только версии ядра достаточным.

## Что должно входить в результат

- `kmod-amneziawg` — нативный модуль ядра.
- `amneziawg-tools` — утилиты AWG, если они нужны выбранной реализации.
- `luci-proto-amneziawg` — протокол LuCI/netifd для создания интерфейса.
- `luci-lib-uqr` — обязательная библиотека LuCI, используемая AWG-протоколом.
- `resolveip` — обязательная утилита разрешения имён для LuCI-протокола; собирается локальным рецептом из C-кода, закреплённого за подписанным релизом ImmortalWrt 24.10.7.
- `luci-i18n-amneziawg-ru` — необязательный русский перевод, если он собирается из PO-файлов upstream.
- Интеграция с Steer: AWG-интерфейс должен обнаруживаться и выбираться как VPN-туннель.
- Проверка метаданных пакета и ABI до публикации релиза.

## Жёсткие требования

1. Собирать под фактическую конфигурацию ядра целевого устройства ImmortalWrt.
2. Перед публикацией проверять точное значение зависимости `kernel (= ...)` внутри IPK.
3. Если ABI не совпадает с целевым ABI, сборка не публикуется как готовая для роутера.
4. Не использовать `--force-depends`, подмену kernel dependency или обход проверки ABI.
5. Не использовать userspace-вариант `amneziawg-go` вместо kernel module.
6. Сборка не должна менять прошивку или конфигурацию Zapret Manager / Steer.
7. Собирать и проверять пакеты в GitHub Actions; сам роутер не использовать как build host.
8. Публиковать только проверенные артефакты с SHA-256, сведениями о commit исходников и ABI.

## Сборка

В `.github/workflows/build-immortalwrt.yml` добавлена ручная GitHub Actions-сборка на официальном **ImmortalWrt 24.10.7 SDK** для `rockchip/armv8`. Workflow не использует OpenWrt SDK и не запускается по расписанию; внешние `actions/checkout` и `actions/upload-artifact` закреплены по commit SHA.

Исходные рецепты берутся из `2Grey/awg-openwrt` по фиксированному commit `7c92bf59fd028621adf0572415b91d532faed3c5` (348 звёзд, 83 форка; commit без подтверждённой подписи). Сами исходники AmneziaWG также закреплены неизменяемыми commit SHA: kernel module `63ed35de3d3f135b17e8eae0b84949e7700303be`, tools `ee0f0a9aa34ff0a0da4b3433b9512781cfe02843`. На момент проверки официальные репозитории имели 570/146 и 315/91 звёзд/форков соответственно. Лицензии: kernel module и tools — GPL-2.0; LuCI-протокол — Apache-2.0.

Workflow:
1. Загружает SDK, `config.buildinfo` и `feeds.buildinfo` с `downloads.immortalwrt.org`, проверяет SHA-256 каждого файла по официальному `sha256sums`, восстанавливает конфигурацию сборки и фиксирует feed revisions самого релиза.
2. Собирает `kmod-amneziawg`, `amneziawg-tools`, `luci-proto-amneziawg`, а также `luci-lib-uqr` из feed revisions SDK и `resolveip` из исходника официального тега ImmortalWrt `v24.10.7` (commit `4d0b5cb709a111add123018c7ce4941997e78fec`).
3. Извлекает IPK control metadata, проверяет архитектуру всех обязательных пакетов, наличие двух зависимостей LuCI-протокола и точное `Depends: kernel (= ...)`; необязательный русский LuCI-перевод проверяется, если собран.
4. Завершает сборку ошибкой, если ABI отличается от указанного. Несовместимые пакеты не загружаются как артефакты.
5. При успехе сохраняет IPK и `BUILD-INFO.txt` как Actions artifact; build info содержит SHA-256 исходного SDK, build-конфигурации, feed revisions и каждого IPK.

Запуск: **Actions → Build AmneziaWG for ImmortalWrt → Run workflow**. Поле `expected_kernel_abi` должно содержать именно `Version` из `opkg status kernel`, а не имя каталога `kmods`.

## Статус

- [x] Зафиксированы параметры целевого роутера.
- [x] Добавлен read-only сборщик диагностики.
- [x] По исходникам Zapret Manager подтверждён встроенный режим Steer `warp_iface` для интерфейса с `proto=amneziawg`; патчить Steer не требуется.
- [x] Добавлена ручная сборка на ImmortalWrt SDK с обязательной проверкой ABI и pinned feeds из `feeds.buildinfo`.
- [x] Добавлены автоматические тесты verifier для ABI, архитектуры, двух обязательных зависимостей LuCI и необязательного русского перевода.
- [x] Реальная сборка ImmortalWrt 24.10.7 SDK завершилась успешно (GitHub Actions run #8).
- [x] Пакеты установлены на NanoPi R3S; `modprobe amneziawg`, `lsmod` и обнаружение протокола через `ubus` проверены.
- [x] Проверена работа трёх WARP-туннелей в Steer: тесты подтвердили подключение, NAT и прохождение трафика через WARP.

## Проверенная сборка

- Workflow run: [Build AmneziaWG for ImmortalWrt — #8](https://github.com/MAKAKAIglitch/ImmortalAmnezia/actions/runs/47388155368).
- Артефакт: `immortal-amnezia-24.10.7-rockchip-armv8` (6 IPK-пакетов и `BUILD-INFO.txt`).
- SHA-256 исходного ZIP Actions artifact: `12f897e6b29b7f2bbb43e2629b12d06c23639f53f8c081096765cb18abb1e5e1`.
- Артефакт Actions временный и истекает 2027-01-03; для долговременной раздачи используется отдельный ручной workflow публикации Release.

**Ограничение совместимости:** готовый `kmod-amneziawg` предназначен только для `rockchip/armv8`, `aarch64_generic` и точного `kernel (= 6.6.159~23375d261da0c0e9da36857794905cf7-r1)`. Совпадения одной архитектуры или номера ядра недостаточно. Для другой прошивки, target или ABI требуется отдельная сборка и проверка.