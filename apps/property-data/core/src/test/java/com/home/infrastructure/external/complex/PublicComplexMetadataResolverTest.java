package com.home.infrastructure.external.complex;

import static org.assertj.core.api.Assertions.assertThat;
import static org.hamcrest.Matchers.startsWith;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.queryParam;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withSuccess;

import com.home.application.ingest.metadata.ComplexMetadataLookup;
import com.home.application.ingest.metadata.ComplexMetadataResolution;
import com.home.domain.complex.metadata.ComplexMetadataFailureKind;
import com.home.domain.complex.metadata.ComplexMetadataStatus;
import java.math.BigDecimal;
import java.time.LocalDate;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.http.MediaType;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class PublicComplexMetadataResolverTest {

    private static final String ODC_APT_PATH = "/api/AptIdInfoSvc/" + "v" + "1/getAptInfo";

    @ParameterizedTest
    @ValueSource(booleans = {false, true})
    @DisplayName("public complex metadata resolver는 ODC + building API 응답을 합쳐 metadata를 반환한다")
    void resolvesCombinedMetadataFromOdcloudAndBuildingApis(boolean singleItem) {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        RestClient.Builder bldBuilder = RestClient.builder().baseUrl("https://apis.example.test");
        MockRestServiceServer bldServer =
                MockRestServiceServer.bindTo(bldBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                bldBuilder.build(),
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);

        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andExpect(request ->
                        assertThat(request.getURI().getRawQuery()).contains("cond%5BPNU::EQ%5D=1168010300107770001"))
                .andExpect(queryParam("serviceKey", "ODC-KEY"))
                .andRespond(withSuccess("""
				{
				  "data": [
				    {
				      "ADRES": "Sample address",
				      "COMPLEX_PK": "COMPLEX-PK-501",
				      "DONG_CNT": 8,
				      "PNU": "1168010300107770001",
				      "UNIT_CNT": 740,
				      "USEAPR_DT": "20150320"
				    }
				  ]
				}
				""", MediaType.APPLICATION_JSON));
        bldServer
                .expect(requestTo(
                        startsWith("https://apis.example.test/1613000/BldRgstHubService/getBrRecapTitleInfo")))
                .andExpect(queryParam("serviceKey", "BLD-KEY"))
                .andRespond(withSuccess(
                        """
				{
				  "response": {
				    "header": {"resultCode": "00", "resultMsg": "NORMAL SERVICE"},
				    "body": {
				      "items": {
				        "item": %s
				          {
				            "mainPurpsCd": "02000",
				            "platArea": "12345.67",
				            "archArea": 2345.67,
				            "bcRat": 22.5,
				            "totArea": 98765.43,
				            "vlRat": 199.8,
				            "hhldCnt": "740",
				            "externalField": true
				          }
				        %s
				      }
				    }
				  }
				}
				""".formatted(singleItem ? "" : "[", singleItem ? "" : "]"), MediaType.APPLICATION_JSON));

        ComplexMetadataResolution resolution =
                resolver.resolve(new ComplexMetadataLookup(null, null, null, "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.RESOLVED);
        assertThat(resolution.metadata().dongCnt()).isEqualTo(8);
        assertThat(resolution.metadata().unitCnt()).isEqualTo(740);
        assertThat(resolution.metadata().platArea()).isEqualByComparingTo(new BigDecimal("12345.67"));
        assertThat(resolution.metadata().archArea()).isEqualByComparingTo(new BigDecimal("2345.67"));
        assertThat(resolution.metadata().totArea()).isEqualByComparingTo(new BigDecimal("98765.43"));
        assertThat(resolution.metadata().bcRat()).isEqualByComparingTo(new BigDecimal("22.5"));
        assertThat(resolution.metadata().vlRat()).isEqualByComparingTo(new BigDecimal("199.8"));
        assertThat(resolution.metadata().useDate()).isEqualTo(LocalDate.of(2015, 3, 20));
        assertThat(resolution.lookupEvidence().lookupPath())
                .isEqualTo(com.home.domain.complex.metadata.ComplexMetadataLookupPath.CANONICAL_PNU);
        odcloudServer.verify();
        bldServer.verify();
    }

    @Test
    @DisplayName("ODC canonical PNU가 없으면 승인된 legacy prefix alias를 정확 조회한다")
    void resolvesApprovedLegacyPnuAliasAfterCanonicalMiss() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                " ",
                "/recap",
                "/title",
                false,
                pnu -> java.util.Optional.of(
                        new com.home.application.ingest.metadata.OdcloudPnuPrefixAlias(7L, "41461262", "41461360")));
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andExpect(request ->
                        assertThat(request.getURI().getRawQuery()).contains("cond%5BPNU::EQ%5D=4146126200109010000"))
                .andRespond(withSuccess("{\"data\": []}", MediaType.APPLICATION_JSON));
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andExpect(request ->
                        assertThat(request.getURI().getRawQuery()).contains("cond%5BPNU::EQ%5D=4146136000109010000"))
                .andRespond(withSuccess("""
				{"data":[{"PNU":"4146136000109010000","COMPLEX_PK":"APT-501","DONG_CNT":8,"UNIT_CNT":740,"USEAPR_DT":"20150320"}]}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(
                new ComplexMetadataLookup(501L, "APT-501", "Legacy Apartment", "4146126200109010000", "양지읍"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.RESOLVED);
        assertThat(resolution.lookupEvidence().lookupPath())
                .isEqualTo(com.home.domain.complex.metadata.ComplexMetadataLookupPath.APPROVED_PREFIX_ALIAS);
        assertThat(resolution.lookupEvidence().resolvedSourcePnu()).isEqualTo("4146136000109010000");
        assertThat(resolution.lookupEvidence().aliasId()).isEqualTo(7L);
        odcloudServer.verify();
    }

    @Test
    @DisplayName("승인 alias 후보의 ODC COMPLEX_PK는 apt_seq와 비교하거나 덮어쓰지 않는다")
    void doesNotCompareApprovedAliasOdcComplexPkWithAptSeq() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().build(),
                null,
                " ",
                "/recap",
                "/title",
                false,
                pnu -> java.util.Optional.of(
                        new com.home.application.ingest.metadata.OdcloudPnuPrefixAlias(7L, "41461262", "41461360")));
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("{\"data\": []}", MediaType.APPLICATION_JSON));
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
				{"data":[{"PNU":"4146136000109010000","COMPLEX_PK":"OTHER","DONG_CNT":8,"UNIT_CNT":740}]}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(
                new ComplexMetadataLookup(501L, "APT-501", "Legacy Apartment", "4146126200109010000", "양지읍"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.PARTIAL);
        assertThat(resolution.metadata().dongCnt()).isEqualTo(8);
        odcloudServer.verify();
    }

    @Test
    @DisplayName("ODC exact PNU 후보가 2건이면 AMBIGUOUS로 남기고 metadata를 반환하지 않는다")
    void ambiguousOdcloudPnuCandidatesReturnAmbiguousResolution() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                " ",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
				{
				  "data": [
				    {"PNU": "1168010300107770001", "DONG_CNT": 8, "UNIT_CNT": 740},
				    {"PNU": "1168010300107770001", "DONG_CNT": 9, "UNIT_CNT": 741}
				  ]
				}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(new ComplexMetadataLookup(
                501L, "APT-LIVE-501", "Live Sample Apartment", "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.AMBIGUOUS);
        assertThat(resolution.metadata()).isNull();
        assertThat(resolution.failureKind()).isEqualTo(ComplexMetadataFailureKind.AMBIGUOUS);
        assertThat(resolution.failureReason()).contains("ODC PNU candidate ambiguous");
        odcloudServer.verify();
    }

    @Test
    @DisplayName("ODC exact PNU 후보가 여럿이어도 단지명이 유일하게 일치하면 그 단지를 RESOLVED한다")
    void picksNameMatchedCandidateAmongMultipleOdcloudPnuCandidates() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                " ",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
				{
				  "data": [
				    {"PNU": "4115010400107270001", "COMPLEX_NM1": "한국아파트", "DONG_CNT": 5, "UNIT_CNT": 796, "USEAPR_DT": "19960401"},
				    {"PNU": "4115010400107270001", "COMPLEX_NM1": "풍림", "DONG_CNT": 4, "UNIT_CNT": 786, "USEAPR_DT": "19970801"}
				  ]
				}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(
                new ComplexMetadataLookup(501L, "APT-501", "한국아파트", "4115010400107270001", "신곡동 727-1"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.RESOLVED);
        assertThat(resolution.metadata().unitCnt()).isEqualTo(796);
        assertThat(resolution.metadata().dongCnt()).isEqualTo(5);
        assertThat(resolution.lookupEvidence().lookupPath())
                .isEqualTo(com.home.domain.complex.metadata.ComplexMetadataLookupPath.CANONICAL_PNU_NAME);
        odcloudServer.verify();
    }

    @Test
    @DisplayName("ODC exact PNU 복수 후보의 부분 이름 일치는 자동 확정하지 않는다")
    void doesNotAutoResolvePartialNameMatch() {
        RestClient.Builder builder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer server = MockRestServiceServer.bindTo(builder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                builder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().build(),
                null,
                " ",
                "/recap",
                "/title",
                false);
        server.expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
			{"data":[
			 {"PNU":"4115010400107270001","COMPLEX_NM1":"한국아파트","DONG_CNT":5,"UNIT_CNT":796},
			 {"PNU":"4115010400107270001","COMPLEX_NM1":"풍림","DONG_CNT":4,"UNIT_CNT":786}
			]}
			""", MediaType.APPLICATION_JSON));

        var resolution =
                resolver.resolve(new ComplexMetadataLookup(501L, "APT-501", "한국", "4115010400107270001", "신곡동"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.AMBIGUOUS);
        assertThat(resolution.metadata()).isNull();
    }

    @Test
    @DisplayName("ODC exact PNU 후보가 여럿이고 이름이 동점이면 AMBIGUOUS로 남긴다")
    void keepsAmbiguousWhenNameScoresTieAmongCandidates() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                " ",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
				{
				  "data": [
				    {"PNU": "1168010300107770001", "COMPLEX_NM1": "삼성래미안", "DONG_CNT": 5, "UNIT_CNT": 500},
				    {"PNU": "1168010300107770001", "COMPLEX_NM1": "삼성래미안", "DONG_CNT": 6, "UNIT_CNT": 600}
				  ]
				}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(
                new ComplexMetadataLookup(501L, "APT-501", "삼성래미안", "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.AMBIGUOUS);
        assertThat(resolution.metadata()).isNull();
        assertThat(resolution.failureKind()).isEqualTo(ComplexMetadataFailureKind.AMBIGUOUS);
        odcloudServer.verify();
    }

    @Test
    @DisplayName("building fallback은 property가 꺼져 있으면 ODC unavailable을 대체하지 않는다")
    void buildingFallbackDisabledDoesNotCallBuildingApi() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        RestClient bldClient = RestClient.builder()
                .baseUrl("https://apis.example.test")
                .requestFactory((uri, method) -> {
                    throw new AssertionError("BLD HTTP request must not be created when fallback is disabled");
                })
                .build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                null,
                "ODC-KEY",
                ODC_APT_PATH,
                bldClient,
                null,
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                false);
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("{\"data\": []}", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(new ComplexMetadataLookup(
                501L, "APT-LIVE-501", "Live Sample Apartment", "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.UNAVAILABLE);
        assertThat(resolution.failureKind()).isEqualTo(ComplexMetadataFailureKind.SOURCE_MISSING);
        odcloudServer.verify();
    }

    @Test
    @DisplayName("ODC와 building resolver는 포털 Encoding service key를 이중 인코딩하지 않는다")
    void resolverDoesNotDoubleEncodePortalEncodedServiceKeys() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        RestClient.Builder bldBuilder = RestClient.builder().baseUrl("https://apis.example.test");
        MockRestServiceServer bldServer =
                MockRestServiceServer.bindTo(bldBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "abc%2Fdef%2Bghi%3D",
                ODC_APT_PATH,
                bldBuilder.build(),
                "https://apis.example.test",
                "jkl%2Fmno%2Bpqr%3D",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);
        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andExpect(request -> assertThat(request.getURI().getRawQuery())
                        .contains("serviceKey=abc%2Fdef%2Bghi%3D")
                        .doesNotContain("serviceKey=abc%252F"))
                .andRespond(withSuccess("""
				{"data": [{"PNU": "1168010300107770001", "DONG_CNT": 8, "UNIT_CNT": 740, "USEAPR_DT": "20150320"}]}
				""", MediaType.APPLICATION_JSON));
        bldServer
                .expect(requestTo(
                        startsWith("https://apis.example.test/1613000/BldRgstHubService/getBrRecapTitleInfo")))
                .andExpect(request -> assertThat(request.getURI().getRawQuery())
                        .contains("serviceKey=jkl%2Fmno%2Bpqr%3D")
                        .doesNotContain("serviceKey=jkl%252F"))
                .andRespond(withSuccess("""
				{
				  "response": {
				    "body": {"items": {"item": [{"mainPurpsCd": "02000", "hhldCnt": 740}]}}
				  }
				}
				""", MediaType.APPLICATION_JSON));

        assertThat(resolver.resolve(new ComplexMetadataLookup(
                                501L, "APT-LIVE-501", "Live Sample Apartment", "1168010300107770001", "Sample address"))
                        .status())
                .isEqualTo(ComplexMetadataStatus.RESOLVED);
        odcloudServer.verify();
        bldServer.verify();
    }

    @Test
    @DisplayName("building fallback 공동주택 후보가 2건이면 AMBIGUOUS로 남긴다")
    void ambiguousBuildingApartmentCandidatesReturnAmbiguousResolution() {
        RestClient.Builder bldBuilder = RestClient.builder().baseUrl("https://apis.example.test");
        MockRestServiceServer bldServer =
                MockRestServiceServer.bindTo(bldBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                RestClient.builder().baseUrl("https://odcloud.example.test").build(),
                "https://odcloud.example.test",
                " ",
                ODC_APT_PATH,
                bldBuilder.build(),
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);
        bldServer
                .expect(requestTo(
                        startsWith("https://apis.example.test/1613000/BldRgstHubService/getBrRecapTitleInfo")))
                .andRespond(withSuccess("""
				{
				  "response": {
				    "body": {
				      "items": {
				        "item": [
				          {"mainPurpsCd": "02000", "hhldCnt": 740},
				          {"mainPurpsCd": "02000", "hhldCnt": 741}
				        ]
				      }
				    }
				  }
				}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(
                new ComplexMetadataLookup(501L, "APT-LIVE-501", "Live Sample Apartment", "1168010300107770001", null));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.AMBIGUOUS);
        assertThat(resolution.failureKind()).isEqualTo(ComplexMetadataFailureKind.AMBIGUOUS);
        assertThat(resolution.failureReason()).contains("building apartment candidate ambiguous");
        bldServer.verify();
    }

    @Test
    @DisplayName("ODC 단일 metadata가 있으면 building 후보가 애매해도 ODC metadata를 보존한다")
    void preservesOdcloudMetadataWhenBuildingSupplementIsAmbiguous() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        RestClient.Builder bldBuilder = RestClient.builder().baseUrl("https://apis.example.test");
        MockRestServiceServer bldServer =
                MockRestServiceServer.bindTo(bldBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                bldBuilder.build(),
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);

        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
				{
				  "data": [
				    {
				      "PNU": "1168010300107770001",
				      "DONG_CNT": 8,
				      "UNIT_CNT": 740,
				      "USEAPR_DT": "20150320"
				    }
				  ]
				}
				""", MediaType.APPLICATION_JSON));
        bldServer
                .expect(requestTo(
                        startsWith("https://apis.example.test/1613000/BldRgstHubService/getBrRecapTitleInfo")))
                .andRespond(withSuccess("""
				{
				  "response": {
				    "body": {
				      "items": {
				        "item": [
				          {"mainPurpsCd": "02000", "hhldCnt": 740},
				          {"mainPurpsCd": "02000", "hhldCnt": 741}
				        ]
				      }
				    }
				  }
				}
				""", MediaType.APPLICATION_JSON));

        var resolution = resolver.resolve(new ComplexMetadataLookup(
                501L, "APT-LIVE-501", "Live Sample Apartment", "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.RESOLVED);
        assertThat(resolution.failureKind()).isNull();
        assertThat(resolution.metadata().dongCnt()).isEqualTo(8);
        assertThat(resolution.metadata().unitCnt()).isEqualTo(740);
        assertThat(resolution.metadata().useDate()).isEqualTo(LocalDate.of(2015, 3, 20));
        odcloudServer.verify();
        bldServer.verify();
    }

    @Test
    @DisplayName("blank service key는 HTTP lookup을 건너뛰고 input insufficient unavailable을 반환한다")
    void blankServiceKeySkipsHttpLookup() {
        RestClient odcloudClient = RestClient.builder()
                .baseUrl("https://odcloud.example.test")
                .requestFactory((uri, method) -> {
                    throw new AssertionError("ODC HTTP request must not be created without service key");
                })
                .build();
        RestClient bldClient = RestClient.builder()
                .baseUrl("https://apis.example.test")
                .requestFactory((uri, method) -> {
                    throw new AssertionError("BLD HTTP request must not be created without service key");
                })
                .build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudClient,
                " ",
                ODC_APT_PATH,
                bldClient,
                " ",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo");

        ComplexMetadataResolution resolution =
                resolver.resolve(new ComplexMetadataLookup(null, null, null, "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.UNAVAILABLE);
        assertThat(resolution.failureKind()).isEqualTo(ComplexMetadataFailureKind.INPUT_INSUFFICIENT);
    }

    @Test
    @DisplayName("metadata resolver는 ODC key나 enabled building key가 없으면 미설정 상태로 보고된다")
    void resolverReportsNotConfiguredWithoutUsableExternalKey() {
        PublicComplexMetadataResolver notConfigured = new PublicComplexMetadataResolver(
                RestClient.builder().baseUrl("https://odcloud.example.test").build(),
                "https://odcloud.example.test",
                " ",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                false);
        PublicComplexMetadataResolver odcloudConfigured = new PublicComplexMetadataResolver(
                RestClient.builder().baseUrl("https://odcloud.example.test").build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                " ",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                false);
        PublicComplexMetadataResolver buildingConfigured = new PublicComplexMetadataResolver(
                RestClient.builder().baseUrl("https://odcloud.example.test").build(),
                "https://odcloud.example.test",
                " ",
                ODC_APT_PATH,
                RestClient.builder().baseUrl("https://apis.example.test").build(),
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);

        assertThat(notConfigured.isConfigured()).isFalse();
        assertThat(odcloudConfigured.isConfigured()).isTrue();
        assertThat(buildingConfigured.isConfigured()).isTrue();
    }

    @Test
    @DisplayName("address가 없어도 canonical PNU로 ODC metadata를 조회한다")
    void resolvesOdcloudMetadataByCanonicalPnuWhenAddressIsMissing() {
        RestClient.Builder odcloudBuilder = RestClient.builder().baseUrl("https://odcloud.example.test");
        MockRestServiceServer odcloudServer =
                MockRestServiceServer.bindTo(odcloudBuilder).build();
        RestClient.Builder bldBuilder = RestClient.builder().baseUrl("https://apis.example.test");
        MockRestServiceServer bldServer =
                MockRestServiceServer.bindTo(bldBuilder).build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudBuilder.build(),
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                bldBuilder.build(),
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);

        odcloudServer
                .expect(requestTo(startsWith("https://odcloud.example.test" + ODC_APT_PATH)))
                .andRespond(withSuccess("""
				{"data":[{"PNU":"1168010300107770001","DONG_CNT":8,"UNIT_CNT":740,"USEAPR_DT":"20150320"}]}
				""", MediaType.APPLICATION_JSON));
        bldServer
                .expect(requestTo(
                        startsWith("https://apis.example.test/1613000/BldRgstHubService/getBrRecapTitleInfo")))
                .andExpect(queryParam("serviceKey", "BLD-KEY"))
                .andRespond(withSuccess("""
				{
				  "response": {
				    "header": {"resultCode": "00", "resultMsg": "NORMAL SERVICE"},
				    "body": {
				      "items": {
				        "item": []
				      }
				    }
				  }
				}
				""", MediaType.APPLICATION_JSON));
        bldServer
                .expect(requestTo(startsWith("https://apis.example.test/1613000/BldRgstHubService/getBrTitleInfo")))
                .andExpect(queryParam("serviceKey", "BLD-KEY"))
                .andRespond(withSuccess("""
				{
				  "response": {
				    "header": {"resultCode": "00", "resultMsg": "NORMAL SERVICE"},
				    "body": {
				      "items": {
				        "item": [
				          {
				            "mainPurpsCd": "02000",
				            "platArea": 12345.67,
				            "archArea": 2345.67,
				            "bcRat": 22.5,
				            "totArea": 98765.43,
				            "vlRat": 199.8,
				            "hhldCnt": 740
				          }
				        ]
				      }
				    }
				  }
				}
				""", MediaType.APPLICATION_JSON));

        ComplexMetadataResolution resolution =
                resolver.resolve(new ComplexMetadataLookup(null, null, null, "1168010300107770001", null));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.RESOLVED);
        assertThat(resolution.failureKind()).isNull();
        assertThat(resolution.metadata().dongCnt()).isEqualTo(8);
        assertThat(resolution.metadata().unitCnt()).isEqualTo(740);
        assertThat(resolution.metadata().platArea()).isEqualByComparingTo(new BigDecimal("12345.67"));
        odcloudServer.verify();
        bldServer.verify();
    }

    @Test
    @DisplayName("ODC RestClientException은 transient failed로 구조화한다")
    void odcloudRestClientExceptionReturnsTransientFailedResolution() {
        RestClient odcloudClient = RestClient.builder()
                .baseUrl("https://odcloud.example.test")
                .requestFactory((uri, method) -> {
                    throw new org.springframework.web.client.ResourceAccessException("timeout serviceKey=secret-value");
                })
                .build();
        RestClient bldClient = RestClient.builder()
                .baseUrl("https://apis.example.test")
                .requestFactory((uri, method) -> {
                    throw new AssertionError("BLD fallback must not hide an ODC transient failure");
                })
                .build();
        PublicComplexMetadataResolver resolver = new PublicComplexMetadataResolver(
                odcloudClient,
                "https://odcloud.example.test",
                "ODC-KEY",
                ODC_APT_PATH,
                bldClient,
                "https://apis.example.test",
                "BLD-KEY",
                "/1613000/BldRgstHubService/getBrRecapTitleInfo",
                "/1613000/BldRgstHubService/getBrTitleInfo",
                true);

        ComplexMetadataResolution resolution =
                resolver.resolve(new ComplexMetadataLookup(null, null, null, "1168010300107770001", "Sample address"));

        assertThat(resolution.status()).isEqualTo(ComplexMetadataStatus.FAILED);
        assertThat(resolution.failureKind()).isEqualTo(ComplexMetadataFailureKind.TRANSIENT);
        assertThat(resolution.failureReason()).contains("serviceKey=[REDACTED]");
    }
}
