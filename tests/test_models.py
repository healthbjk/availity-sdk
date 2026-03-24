from datetime import date

from availity.models.common import PatientRef, PayerRef, ProviderRef, SubscriberRef
from availity.models.coverages import CoverageRequest, CoverageResponse, Plan
from availity.models.claim_status import ClaimStatusRequest, ClaimDetail
from availity.models.service_reviews import ServiceReviewRequest, ServiceReviewResponse
from availity.models.payers import Payer
from availity.models.providers import Provider


class TestCommonModels:
    def test_payer_ref_alias(self):
        payer = PayerRef(payerId="BCBS", payerName="Blue Cross")
        assert payer.id == "BCBS"
        assert payer.name == "Blue Cross"
        dumped = payer.model_dump(by_alias=True)
        assert dumped["payerId"] == "BCBS"

    def test_provider_ref(self):
        provider = ProviderRef(npi="1234567890", lastName="Smith")
        assert provider.npi == "1234567890"
        assert provider.last_name == "Smith"

    def test_patient_ref(self):
        patient = PatientRef(
            firstName="John",
            lastName="Doe",
            birthDate="1990-01-15",
        )
        assert patient.first_name == "John"
        assert patient.birth_date == date(1990, 1, 15)

    def test_subscriber_ref(self):
        sub = SubscriberRef(memberId="ABC123")
        assert sub.member_id == "ABC123"


class TestCoverageModels:
    def test_coverage_request_serialization(self):
        req = CoverageRequest(
            payerId="BCBS",
            providerNpi="1234567890",
            memberId="MEM001",
            patientBirthDate="1990-01-15",
            patientLastName="Smith",
            patientFirstName="John",
        )
        data = req.model_dump(by_alias=True, exclude_none=True)
        assert data["payerId"] == "BCBS"
        assert data["providerNpi"] == "1234567890"
        assert data["subscriberRelationship"] == "18"

    def test_coverage_response_from_dict(self):
        resp = CoverageResponse.model_validate({
            "statusCode": "4",
            "statusDescription": "Complete",
            "plans": [{"name": "Gold Plan", "status": "Active"}],
        })
        assert resp.status_code == "4"
        assert len(resp.plans) == 1
        assert resp.plans[0].name == "Gold Plan"


class TestClaimStatusModels:
    def test_claim_status_request(self):
        req = ClaimStatusRequest(
            payerId="AETNA",
            providerNpi="1234567890",
            subscriberMemberId="MEM002",
            patientLastName="Doe",
            patientFirstName="Jane",
            patientBirthDate="1985-06-20",
        )
        data = req.model_dump(by_alias=True, exclude_none=True)
        assert data["payerId"] == "AETNA"
        assert data["subscriberMemberId"] == "MEM002"

    def test_claim_detail(self):
        detail = ClaimDetail(
            claimStatus="Finalized",
            claimStatusCode="F1",
            paidAmount="1500.00",
        )
        assert detail.claim_status == "Finalized"
        assert detail.paid_amount == "1500.00"


class TestServiceReviewModels:
    def test_service_review_request(self):
        req = ServiceReviewRequest(
            payerId="BCBS",
            requestTypeCode="HS",
            providerNpi="1234567890",
            memberId="MEM003",
            patientLastName="Brown",
            patientFirstName="Alice",
            patientBirthDate="1975-03-10",
            diagnosisCodes=["M54.5"],
            procedureCodes=["72148"],
        )
        data = req.model_dump(by_alias=True, exclude_none=True)
        assert data["requestTypeCode"] == "HS"
        assert data["diagnosisCodes"] == ["M54.5"]

    def test_service_review_response(self):
        resp = ServiceReviewResponse.model_validate({
            "statusCode": "4",
            "decision": "A1",
            "referenceNumber": "AUTH123456",
        })
        assert resp.decision == "A1"
        assert resp.reference_number == "AUTH123456"


class TestPayer:
    def test_payer_model(self):
        payer = Payer.model_validate({
            "id": "BCBS",
            "name": "Blue Cross Blue Shield",
            "supportsEligibility": True,
            "supportsClaimStatus": True,
        })
        assert payer.id == "BCBS"
        assert payer.supports_eligibility is True


class TestProvider:
    def test_provider_model(self):
        provider = Provider.model_validate({
            "npi": "1234567890",
            "lastName": "Smith",
            "firstName": "Dr. John",
            "taxonomyCode": "207Q00000X",
        })
        assert provider.npi == "1234567890"
        assert provider.taxonomy_code == "207Q00000X"
