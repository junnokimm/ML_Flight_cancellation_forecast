from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time

def crawl_hourly_table(stnCd, year, month, ele, ele_name):
    options = webdriver.ChromeOptions()
    options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)

    url = f"https://amo.kma.go.kr/weather/stat/stat-hourly.do?stnCd={stnCd}&year={year}&month={month}&ele={ele}"
    driver.get(url)

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "table"))
        )
        table = driver.find_element(By.TAG_NAME, "table")
        rows = table.find_elements(By.TAG_NAME, "tr")
    except Exception as e:
        print(f"[ERROR] {ele_name} 테이블 로딩 실패 ({year}-{month}): {e}")
        driver.quit()
        return None

    result = []

    for i in range(1, len(rows)):
        tds = rows[i].find_elements(By.TAG_NAME, "td")
        if len(tds) != 25:
            continue

        day = tds[0].text.strip().zfill(2)
        date = f"{year}-{str(month).zfill(2)}-{day}"

        for hour_index in range(1, 25):
            value = tds[hour_index].text.strip()
            if value:
                hour = f"{hour_index:02d}:00"
                result.append([date, hour, value])

    driver.quit()

    df = pd.DataFrame(result, columns=["날짜", "시간", ele_name])
    df.to_csv(f"{ele_name}_{stnCd}_{year}_{str(month).zfill(2)}.csv", index=False, encoding='utf-8-sig')
    return df

def crawl_all_elements(stnCd="RKPC", start_year=2022, end_year=2024):
    elements = {
        "풍향": 0,
        "풍속": 1,
        "시정": 2,
        "전운량": 3,
        "최저운고": 4,
        "기온": 5,
        "강수량": 6,
        "적설": 7,
    }

    for ele_name, ele in elements.items():
        print(f"🌐 시작: [{ele_name}]")
        for year in range(start_year, end_year + 1):
            for month in range(1, 13):
                try:
                    print(f"  ▶ 수집 중: {year}-{str(month).zfill(2)}")
                    df = crawl_hourly_table(stnCd, year, month, ele, ele_name)
                    if df is not None and not df.empty:
                        print(f"    ✅ 완료: {len(df)}행 저장됨")
                    else:
                        print(f"    ⚠️ 데이터 없음 또는 실패")
                except Exception as e:
                    print(f"    🔴 예외 발생: {e}")
                time.sleep(1)

crawl_all_elements(stnCd="RKPC", start_year=2022, end_year=2024)