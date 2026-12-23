import http from "k6/http";
import { check, sleep } from "k6";

const BASE_URL = __ENV.BASE_URL || "http://127.0.0.1:8000";

export const options = {
  vus: 10,
  duration: "30s",
  thresholds: {
    http_req_duration: ["p(95)<300"],
    http_req_failed: ["rate<0.01"],
  },
};

export default function () {
  const response = http.get(`${BASE_URL}/api/books`);
  check(response, { "каталог отвечает 200": (r) => r.status === 200 });
  sleep(1);

    const body = JSON.stringify({
        items: [
        {
            book_id: 1,
            qty: 2,
        },
        ],
        loyalty: "none",
        promo_code: "",
        delivery: "pickup",
    });

    const params = {
        headers: {
            "Content-Type": "application/json",
        },
    };

    const res = http.post(`${BASE_URL}/api/quote`, body, params);
    check(res, {
        "Расчёт стоимости возвращает 200": (r) => r.status === 200,
        "Итоговая сумма равна 1099": (r) => {
            const data = r.json();
            return data.total === 1099.00;
        }
    });
    sleep(1);
}

