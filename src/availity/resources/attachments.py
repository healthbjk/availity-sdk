from __future__ import annotations

from pathlib import Path

from availity.models.attachments import Attachment, AttachmentRequest, AttachmentsEnvelope
from availity.resources.base import BaseResource


class AttachmentsResource(BaseResource):
    """Claim attachments resource."""

    BASE_PATH = "/availity/v1/attachments"

    def submit(
        self,
        request: AttachmentRequest,
        file_path: str | Path,
    ) -> Attachment:
        """Submit a claim attachment with a file.

        Args:
            request: Attachment metadata.
            file_path: Path to the file to upload.

        Returns:
            The created attachment.
        """
        file_path = Path(file_path)
        metadata = request.model_dump(by_alias=True, exclude_none=True)

        # TODO: Implement proper multipart file upload when API spec is confirmed
        response = self._transport.request(
            "POST",
            self.BASE_PATH,
            data=metadata,
        )

        return Attachment.model_validate(response.json())

    def get(self, attachment_id: str) -> Attachment:
        """Get attachment details by ID."""
        response = self._get(f"{self.BASE_PATH}/{attachment_id}")
        return Attachment.model_validate(response.json())

    def list(self, *, offset: int = 0, limit: int = 50) -> AttachmentsEnvelope:
        """List attachments."""
        response = self._get(
            self.BASE_PATH,
            params={"offset": offset, "limit": limit},
        )
        return AttachmentsEnvelope.model_validate(response.json())
