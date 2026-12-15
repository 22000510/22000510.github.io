import os
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    RunReportRequest,
)
from google.oauth2 import service_account


# GitHub Secrets에서 인증 정보 가져오기
property_id = os.environ["GA_PROPERTY_ID"]

credentials = service_account.Credentials.from_service_account_info(
    json.loads(os.environ["GA_CREDENTIALS"]),
    scopes=["https://www.googleapis.com/auth/analytics.readonly"],
)

client = BetaAnalyticsDataClient(credentials=credentials)


# 방문자 수 조회 함수
def get_visitors(start_date, end_date):
    request = RunReportRequest(
        property=f"properties/{property_id}",
        metrics=[Metric(name="totalUsers")],
        date_ranges=[
            DateRange(
                start_date=start_date,
                end_date=end_date,
            )
        ],
    )

    response = client.run_report(request)

    if response.rows:
        return int(response.rows[0].metric_values[0].value)

    return 0
def get_total_visitors():
    request = RunReportRequest(
        property=f"properties/{property_id}",
        dimensions=[Dimension(name="date")],
        metrics=[Metric(name="totalUsers")],
        date_ranges=[
            DateRange(
                start_date="2020-01-01",
                end_date="today",
            )
        ],
        limit=100000,
    )

    response = client.run_report(request)

    return sum(
        int(row.metric_values[0].value)
        for row in response.rows
    )

today = get_visitors("today", "today")
total = get_total_visitors()

# JSON 파일 경로
path = Path("assets/data/visitors.json")
path.parent.mkdir(parents=True, exist_ok=True)

# 기존 방문자 데이터 불러오기
old_data = {}

if path.exists():
    old_data = json.loads(
        path.read_text(encoding="utf-8")
    )

# 방문자 수 변경 여부 확인
if (
    old_data.get("today") == today
    and old_data.get("total") == total
):
    print("No changes in visitor count.")

else:
    # 새로운 방문자 데이터 생성
    data = {
        "today": today,
        "total": total,
        "updated_at": datetime.now(
            ZoneInfo("Asia/Seoul")
        ).isoformat(),
    }

    # JSON 파일 업데이트
    path.write_text(
        json.dumps(data, indent=2),
        encoding="utf-8",
    )

    print("Visitor data updated successfully.")
    print(data)