import unittest
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.data_foundation import (
    CARBON_SOURCE_REGISTRY,
    PRODUCT_SNAPSHOT,
    validate_data_contract,
)


class GreenDataContractTest(unittest.TestCase):
    def test_product_snapshot_has_at_least_50_products(self):
        self.assertGreaterEqual(len(PRODUCT_SNAPSHOT), 50, "상품 스냅샷은 최소 50개 이상이어야 합니다.")

    def test_every_product_has_carbon_source_and_certification_metadata(self):
        errors = validate_data_contract()
        self.assertEqual([], errors, "상품별 인증정보와 탄소계수 출처가 모두 유효해야 합니다.")

    def test_source_registry_versions_are_explicit(self):
        self.assertGreaterEqual(len(CARBON_SOURCE_REGISTRY), 4, "탄소계수 출처는 최소 4단계 우선순위를 가져야 합니다.")
        for source in CARBON_SOURCE_REGISTRY:
            self.assertTrue(source["id"], "출처 ID가 필요합니다.")
            self.assertTrue(source["version"], "출처 버전이 필요합니다.")
            self.assertTrue(source["retrieved_at"], "출처 수집일이 필요합니다.")


if __name__ == "__main__":
    unittest.main()
