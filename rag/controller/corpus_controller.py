from ninja_extra import api_controller, ControllerBase, http_post, http_get


@api_controller("/rag", tags=["Rag"])
class RagCorpusController(ControllerBase):

    @http_post("/{company_id}/store", tags=["Corpus"])
    def create_store(self):
        pass

    @http_get("/{company_id}/store/{store_id}", tags=["Corpus"])
    def get_store(self):
        pass

    @http_post("/{company_id}/store/{store_id}/upload", tags=["Corpus"])
    def upload_document(self):
        pass
