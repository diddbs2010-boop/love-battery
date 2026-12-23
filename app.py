
!pip -q install gradio

import gradio as gr
import pandas as pd

# 프로그램 이름
TITLE = "사랑의 빴떼리"

# 전해질별 특성 점수 (1~5점, 탐구용 예시 데이터)
electrolytes = {
    "황화물계": {
        "이온전도도": 5,
        "화학적 안정성": 2,
        "계면 안정성": 3,
        "기계적 특성": 3
    },
    "산화물계": {
        "이온전도도": 3,
        "화학적 안정성": 5,
        "계면 안정성": 3,
        "기계적 특성": 2
    },
    "고분자계": {
        "이온전도도": 2,
        "화학적 안정성": 3,
        "계면 안정성": 4,
        "기계적 특성": 5
    }
}

# 사용 목적별 기본 중요도
presets = {
    "전기자동차용": [5, 4, 4, 2],
    "휴대용 전자기기용": [4, 4, 4, 5],
    "에너지 저장 장치용": [3, 5, 4, 3]
}

criteria = [
    "이온전도도",
    "화학적 안정성",
    "계면 안정성",
    "기계적 특성"
]

def analyze(purpose, ion, chemical, interface, mechanical):

    weights = [ion, chemical, interface, mechanical]

    results = {}

    for name, properties in electrolytes.items():
        score = sum(
            properties[criteria[i]] * weights[i]
            for i in range(4)
        ) / sum(weights)

        results[name] = round(score, 2)

    ranking = sorted(
        results.items(),
        key=lambda x: x[1],
        reverse=True
    )

    winner = ranking[0][0]

    result_text = f"""
## 추천 결과

**선택한 사용 목적:** {purpose}

**가장 적합한 전해질: {winner}**

가중치 기반 종합 점수에서 가장 높은 평가를 받았습니다.

### 전해질별 평가 순위
"""

    for i, (name, score) in enumerate(ranking, 1):
        result_text += f"\n{i}위. **{name}** — {score}점"

    result_text += """

### 분석 기준
각 특성의 중요도에 따라 가중치를 적용하여
전해질별 종합 점수를 계산했습니다.

※ 본 점수는 프로그램 작동을 위한 탐구용 예시 데이터이며,
실제 문헌의 측정값이나 실험 결과를 의미하지 않습니다.
"""

    table = pd.DataFrame(
        electrolytes
    ).T

    table["종합 점수"] = [
        results[name] for name in electrolytes
    ]

    table = table.sort_values(
        "종합 점수",
        ascending=False
    )

    file_path = "/content/전고체배터리_분석결과.csv"
    table.to_csv(
        file_path,
        encoding="utf-8-sig"
    )

    return result_text, table, file_path


def update_weights(purpose):
    return presets[purpose]


with gr.Blocks(title=TITLE) as demo:

    gr.Markdown(
        """
        # 🔋 사랑의 빴떼리

        ### AI 활용 전고체 배터리 고체 전해질 추천 프로그램

        사용 목적과 중요하게 생각하는 특성을 선택하면
        적합한 고체 전해질을 분석하고 추천합니다.
        """
    )

    purpose = gr.Dropdown(
        choices=list(presets.keys()),
        value="전기자동차용",
        label="배터리 사용 목적"
    )

    gr.Markdown("## 특성별 중요도 설정")

    ion = gr.Slider(
        1, 5, value=5, step=1,
        label="이온전도도 중요도"
    )

    chemical = gr.Slider(
        1, 5, value=4, step=1,
        label="화학적 안정성 중요도"
    )

    interface = gr.Slider(
        1, 5, value=4, step=1,
        label="계면 안정성 중요도"
    )

    mechanical = gr.Slider(
        1, 5, value=2, step=1,
        label="기계적 특성 중요도"
    )

    purpose.change(
        fn=update_weights,
        inputs=purpose,
        outputs=[ion, chemical, interface, mechanical]
    )

    analyze_button = gr.Button(
        "전해질 추천하기",
        variant="primary"
    )

    result = gr.Markdown()

    comparison = gr.Dataframe(
        label="전해질별 특성 및 종합 점수 비교"
    )

    download = gr.File(
        label="분석 결과 CSV 다운로드"
    )

    analyze_button.click(
        fn=analyze,
        inputs=[
            purpose,
            ion,
            chemical,
            interface,
            mechanical
        ],
        outputs=[
            result,
            comparison,
            download
        ]
    )

demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860))
)
