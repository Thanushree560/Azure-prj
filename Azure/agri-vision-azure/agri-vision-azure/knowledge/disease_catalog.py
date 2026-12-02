"""Canonical 12-class crop disease knowledge base (English & Kannada) for Tomato, Potato, and Corn."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DiseaseInfo:
    class_key: str
    crop_en: str
    crop_kn: str
    disease_en: str
    disease_kn: str
    is_healthy: bool
    pathogen_type_en: str
    pathogen_type_kn: str
    causal_agent: str
    severity_risk: str
    symptoms_en: list[str]
    symptoms_kn: list[str]
    prevention_en: list[str]
    prevention_kn: list[str]
    sanitation_en: list[str]
    sanitation_kn: list[str]
    caution_en: str
    caution_kn: str


DISEASE_CATALOG: dict[str, DiseaseInfo] = {
    "Tomato___Early_blight": DiseaseInfo(
        class_key="Tomato___Early_blight",
        crop_en="Tomato",
        crop_kn="ಟೊಮ್ಯಾಟೊ (Tomato)",
        disease_en="Early blight",
        disease_kn="ಆರಂಭಿಕ ಅಂಗಮಾರಿ ರೋಗ (Early blight)",
        is_healthy=False,
        pathogen_type_en="Fungal infection",
        pathogen_type_kn="ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal)",
        causal_agent="Alternaria solani",
        severity_risk="Moderate to High",
        symptoms_en=[
            "Dark brown to black spots with concentric target-like rings on older lower leaves.",
            "Yellow halo (chlorosis) surrounding brown necrotic lesions.",
            "Premature yellowing and leaf drop starting from the base of the plant.",
        ],
        symptoms_kn=[
            "ಹಳೆಯ ಕೆಳಗಿನ ಎಲೆಗಳ ಮೇಲೆ ವೃತ್ತಾಕಾರದ ಉಂಗುರಗಳಂತಹ ಕಡು ಕಂದು ಅಥವಾ ಕಪ್ಪು ಕಲೆಗಳು.",
            "ಕಂದು ಕಲೆಗಳ ಸುತ್ತ ಹಳದಿ ಬಣ್ಣದ ವಲಯ ಕಂಡುಬರುವುದು.",
            "ಸಸ್ಯದ ಕೆಳಭಾಗದಿಂದ ಎಲೆಗಳು ಬೇಗನೆ ಹಳದಿಯಾಗಿ ಉದುರುವುದು.",
        ],
        prevention_en=[
            "Use drip or furrow irrigation instead of overhead watering to keep foliage dry.",
            "Maintain adequate plant spacing and stake/prune lower branches for airflow.",
            "Rotate crops away from tomato and potato for at least 2–3 seasons.",
        ],
        prevention_kn=[
            "ಎಲೆಗಳು ಒಣಗಿರಲು ಮೇಲ್ಭಾಗದ ನೀರಾವರಿಗಿಂತ ಹನಿ ನೀರಾವರಿ ಬಳಸಿ.",
            "ಗಾಳಿಯ ಸಂಚಾರಕ್ಕಾಗಿ ಸಸ್ಯಗಳ ನಡುವೆ ಸೂಕ್ತ ಅಂತರ ಮತ್ತು ಆಧಾರ ಕೋಲುಗಳನ್ನು ನೀಡಿ.",
            "ಕನಿಷ್ಠ 2–3 ಹಂಗಾಮುಗಳವರೆಗೆ ಟೊಮ್ಯಾಟೊ ಮತ್ತು ಆಲೂಗಡ್ಡೆ ಬೆಳೆಗಳ ಬದಲಾವಣೆ (Crop rotation) ಮಾಡಿ.",
        ],
        sanitation_en=[
            "Carefully remove heavily infected lower leaves and dispose of them away from the field.",
            "Avoid working in the plot when leaves are wet from dew or rain.",
            "Clear crop debris after harvest to reduce overwintering fungal spores.",
        ],
        sanitation_kn=[
            "ತೀವ್ರವಾಗಿ ಸೋಂಕಿತ ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ಕಿತ್ತು ಜಮೀನಿನಿಂದ ದೂರ ವಿಲೇವಾರಿ ಮಾಡಿ.",
            "ಇಬ್ಬನಿ ಅಥವಾ ಮಳೆಯಿಂದ ಎಲೆಗಳು ಒದ್ದೆಯಾಗಿರುವಾಗ ತೋಟದಲ್ಲಿ ಕೆಲಸ ಮಾಡುವುದನ್ನು ತಪ್ಪಿಸಿ.",
            "ಕೊಯ್ಲಿನ ನಂತರ ಬೆಳೆ ತ್ಯಾಜ್ಯವನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ ಶಿಲೀಂಧ್ರ ಬೀಜಕಗಳನ್ನು ಕಡಿಮೆ ಮಾಡಿ.",
        ],
        caution_en="Preliminary AI screening only. Consult a local Agricultural Extension Officer / KVK before selecting any fungicide.",
        caution_kn="ಇದು ಪ್ರಾಥಮಿಕ AI ಪರೀಕ್ಷೆ ಮಾತ್ರ. ಯಾವುದೇ ಔಷಧಿ ಸಿಂಪಡಿಸುವ ಮೊದಲು ಕೃಷಿ ವಿಸ್ತರಣಾ ಅಧಿಕಾರಿ ಅಥವಾ KVK ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    ),
    "Tomato___Late_blight": DiseaseInfo(
        class_key="Tomato___Late_blight",
        crop_en="Tomato",
        crop_kn="ಟೊಮ್ಯಾಟೊ (Tomato)",
        disease_en="Late blight",
        disease_kn="ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ (Late blight)",
        is_healthy=False,
        pathogen_type_en="Oomycete (water mold) infection",
        pathogen_type_kn="ಜಲ-ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Oomycete)",
        causal_agent="Phytophthora infestans",
        severity_risk="High (Fast-spreading)",
        symptoms_en=[
            "Irregular water-soaked pale green to dark brown/black patches on leaves.",
            "White cottony or fuzzy mold growth visible on the leaf underside in humid weather.",
            "Rapid leaf collapse and dark lesions spreading to stems and fruits.",
        ],
        symptoms_kn=[
            "ಎಲೆಗಳ ಮೇಲೆ ನೀರು ಕುಡಿದಂತಹ ತಿಳಿ ಹಸಿರು ಅಥವಾ ಕಡು ಕಂದು/ಕಪ್ಪು ಅನಿರ್ದಿಷ್ಟ ಕಲೆಗಳು.",
            "ತೇವಾಂಶ ಹೆಚ್ಚಿದ್ದಾಗ ಎಲೆಯ ಕೆಳಭಾಗದಲ್ಲಿ ಬಿಳಿ ಹತ್ತಿಯಂತಹ ಬೆಳವಣಿಗೆ ಕಾಣಿಸುತ್ತದೆ.",
            "ಎಲೆಗಳು ವೇಗವಾಗಿ ಕೊಳೆತು ಕಾಂಡ ಮತ್ತು ಕಾಯಿಗಳಿಗೂ ಕಪ್ಪು ಕಲೆ ಹರಡಬಹುದು.",
        ],
        prevention_en=[
            "Monitor fields closely during cool, misty, or continuous rainy weather.",
            "Ensure raised beds and proper field drainage to avoid standing moisture.",
            "Avoid planting tomatoes next to infected potato fields.",
        ],
        prevention_kn=[
            "ತಂಪಾದ, ಮಂಜು ಅಥವಾ ನಿರಂತರ ಮಳೆಯ ವಾತಾವರಣದಲ್ಲಿ ಬೆಳೆಯನ್ನು ನಿತ್ಯ ಪರಿಶೀಲಿಸಿ.",
            "ನೀರು ನಿಲ್ಲದಂತೆ ಎತ್ತರದ ಮಡಿಗಳು ಮತ್ತು ಉತ್ತಮ ಒಳಚರಂಡಿ ವ್ಯವಸ್ಥೆ ಮಾಡಿ.",
            "ಸೋಂಕಿತ ಆಲೂಗಡ್ಡೆ ಜಮೀನಿನ ಪಕ್ಕದಲ್ಲಿ ಟೊಮ್ಯಾಟೊ ಬೆಳೆಯುವುದನ್ನು ತಪ್ಪಿಸಿ.",
        ],
        sanitation_en=[
            "Immediately isolate and destroy severely blighted plants—do not compost them.",
            "Sanitize pruning tools and hands after inspecting affected rows.",
            "Eliminate volunteer tomato and potato plants near field borders.",
        ],
        sanitation_kn=[
            "ತೀವ್ರವಾಗಿ ಬಾಧಿತ ಸಸ್ಯಗಳನ್ನು ತಕ್ಷಣ ತೆಗೆದು ನಾಶಪಡಿಸಿ; ಗೊಬ್ಬರ ಗುಂಡಿಗೆ ಹಾಕಬೇಡಿ.",
            "ಸೋಂಕಿತ ಸಾಲುಗಳನ್ನು ಮುಟ್ಟಿದ ನಂತರ ಕತ್ತರಿ ಮತ್ತು ಕೈಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
            "ಜಮೀನಿನ ಬದುವಿನಲ್ಲಿ ಬೆಳೆಯುವ ಸ್ವಯಂಸೇವಕ ಟೊಮ್ಯಾಟೊ/ಆಲೂಗಡ್ಡೆ ಗಿಡಗಳನ್ನು ತೆಗೆದುಹಾಕಿ.",
        ],
        caution_en="Late blight spreads rapidly in humid weather. Seek urgent confirmation from an Agricultural Extension Officer.",
        caution_kn="ತೇವಾಂಶದಲ್ಲಿ ಈ ರೋಗ ವೇಗವಾಗಿ ಹರಡುತ್ತದೆ. ತಕ್ಷಣ ಕೃಷಿ ಅಧಿಕಾರಿಯ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    ),
    "Tomato___Bacterial_spot": DiseaseInfo(
        class_key="Tomato___Bacterial_spot",
        crop_en="Tomato",
        crop_kn="ಟೊಮ್ಯಾಟೊ (Tomato)",
        disease_en="Bacterial spot",
        disease_kn="ಬ್ಯಾಕ್ಟೀರಿಯಾ ಚುಕ್ಕೆ ರೋಗ (Bacterial spot)",
        is_healthy=False,
        pathogen_type_en="Bacterial infection",
        pathogen_type_kn="ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕು (Bacterial)",
        causal_agent="Xanthomonas spp.",
        severity_risk="Moderate",
        symptoms_en=[
            "Small, dark, water-soaked circular spots (1–3 mm) scattered across leaf blades.",
            "Spots turn dark brown to black and may leave tiny shot-holes when centers dry.",
            "Yellowing of leaf tissue between clustered spots, leading to leaf drop.",
        ],
        symptoms_kn=[
            "ಎಲೆಗಳ ಮೇಲೆ ಸಣ್ಣ, ಕಪ್ಪು ಮತ್ತು ನೀರು ಕುಡಿದಂತಹ ವೃತ್ತಾಕಾರದ ಚುಕ್ಕೆಗಳು (1–3 ಮಿಮೀ).",
            "ಕಲೆಗಳು ಕಡು ಕಂದು/ಕಪ್ಪಾಗಿ ಒಣಗಿ ಸಣ್ಣ ರಂಧ್ರಗಳಂತೆ ಕಾಣಬಹುದು.",
            "ಒಟ್ಟಾಗಿರುವ ಚುಕ್ಕೆಗಳ ನಡುವೆ ಎಲೆ ಹಳದಿಯಾಗಿ ಉದುರುತ್ತದೆ.",
        ],
        prevention_en=[
            "Start with certified disease-free seeds or healthy nursery transplants.",
            "Avoid overhead sprinklers that splash bacteria from soil or neighboring leaves.",
            "Use plastic or organic mulch to reduce soil splash onto lower leaves.",
        ],
        prevention_kn=[
            "ಪ್ರಮಾಣೀಕೃತ ರೋಗಮುಕ್ತ ಬೀಜಗಳು ಮತ್ತು ಆರೋಗ್ಯಕರ ಸಸಿಗಳನ್ನು ಮಾತ್ರ ಬಳಸಿ.",
            "ಮಣ್ಣಿನಿಂದ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಚಿಮ್ಮುವ ಮೇಲ್ಭಾಗದ ಸಿಂಪರಣೆ ನೀರಾವರಿ ತಪ್ಪಿಸಿ.",
            "ಮಣ್ಣಿನ ಸಿಂಪರಣೆ ತಡೆಯಲು ಮಲ್ಚಿಂಗ್ (ಹೊದಿಕೆ) ಬಳಸಿ.",
        ],
        sanitation_en=[
            "Remove badly spotted seedlings and lower leaves early in the season.",
            "Wash tools and crates between blocks; avoid handling wet plants.",
            "Rotate with non-solanaceous crops (e.g., maize, pulses) for 2+ years.",
        ],
        sanitation_kn=[
            "ಆರಂಭದಲ್ಲೇ ಹೆಚ್ಚು ಚುಕ್ಕೆಗಳಿರುವ ಸಸಿಗಳು ಮತ್ತು ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ.",
            "ಉಪಕರಣಗಳು ಮತ್ತು ಬುಟ್ಟಿಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ; ಒದ್ದೆ ಗಿಡಗಳನ್ನು ಮುಟ್ಟಬೇಡಿ.",
            "2+ ವರ್ಷಗಳ ಕಾಲ ದ್ವಿದಳ ಧಾನ್ಯ ಅಥವಾ ಮೆಕ್ಕೆಜೋಳದಂತಹ ಬೇರೆ ಬೆಳೆಗಳನ್ನು ಬೆಳೆಯಿರಿ.",
        ],
        caution_en="Fungal sprays do not control bacterial diseases. Confirm with an agricultural specialist before treatment.",
        caution_kn="ಶಿಲೀಂಧ್ರನಾಶಕಗಳು ಬ್ಯಾಕ್ಟೀರಿಯಾ ರೋಗಕ್ಕೆ ಕೆಲಸ ಮಾಡುವುದಿಲ್ಲ. ಚಿಕಿತ್ಸೆಗೆ ಮುನ್ನ ಕೃಷಿ ತಜ್ಞರಿಂದ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
    ),
    "Tomato___Leaf_mold": DiseaseInfo(
        class_key="Tomato___Leaf_mold",
        crop_en="Tomato",
        crop_kn="ಟೊಮ್ಯಾಟೊ (Tomato)",
        disease_en="Leaf mold",
        disease_kn="ಎಲೆ ಬೂಷ್ಟು ರೋಗ (Leaf mold)",
        is_healthy=False,
        pathogen_type_en="Fungal infection",
        pathogen_type_kn="ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal)",
        causal_agent="Passalora fulva",
        severity_risk="Moderate",
        symptoms_en=[
            "Pale green to bright yellow irregular patches on the upper leaf surface.",
            "Olive-green to velvety purple-brown mold patches directly beneath on the underside.",
            "Leaves curl, dry out, and drop prematurely in humid polyhouse or dense crops.",
        ],
        symptoms_kn=[
            "ಎಲೆಯ ಮೇಲ್ಭಾಗದಲ್ಲಿ ತಿಳಿ ಹಸಿರು ಅಥವಾ ಹಳದಿ ಬಣ್ಣದ ಮಚ್ಚೆಗಳು.",
            "ಅದರ ಕೆಳಭಾಗದಲ್ಲಿ ಆಲಿವ್-ಹಸಿರು ಅಥವಾ ವೆಲ್ವೆಟ್ ರೀತಿಯ ಕಂದು ಬೂಷ್ಟು ಬೆಳವಣಿಗೆ.",
            "ತೇವಾಂಶ ಹೆಚ್ಚಿರುವ ಪಾಲಿಹೌಸ್ ಅಥವಾ ದಟ್ಟ ಬೆಳೆಯಲ್ಲಿ ಎಲೆಗಳು ಸುತ್ತಿಕೊಂಡು ಒಣಗುತ್ತವೆ.",
        ],
        prevention_en=[
            "Improve ventilation in greenhouses/polyhouses and reduce relative humidity below 85%.",
            "Water at the base early in the morning so moisture evaporates before nightfall.",
            "Prune suckers and dense foliage to maximize air movement.",
        ],
        prevention_kn=[
            "ಪಾಲಿಹೌಸ್/ಹಸಿರುಮನೆಗಳಲ್ಲಿ ಗಾಳಿಯ ಸಂಚಾರ ಹೆಚ್ಚಿಸಿ ತೇವಾಂಶವನ್ನು 85% ಕ್ಕಿಂತ ಕಡಿಮೆ ಇರಿಸಿ.",
            "ಸಂಜೆಗಿಂತ ಮುಂಚೆ ತೇವಾಂಶ ಒಣಗಲು ಬೆಳಿಗ್ಗೆ ಬುಡಕ್ಕೆ ನೀರು ಹಾಕಿ.",
            "ಗಾಳಿ ಸರಾಗವಾಗಿ ಬೀಸಲು ದಟ್ಟವಾದ ಎಲೆಗಳು ಮತ್ತು ಕವಲುಗಳನ್ನು ಕತ್ತರಿಸಿ.",
        ],
        sanitation_en=[
            "Collect and remove fallen moldy leaves gently to avoid spreading spores.",
            "Disinfect greenhouse stakes, trellises, and wires between crop cycles.",
            "Dispose of plant residues away from nursery areas.",
        ],
        sanitation_kn=[
            "ಬೀಜಕಗಳು ಹರಡದಂತೆ ಬಿದ್ದ ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ನಿಧಾನವಾಗಿ ಸಂಗ್ರಹಿಸಿ ತೆಗೆಯಿರಿ.",
            "ಬೆಳೆ ಚಕ್ರಗಳ ನಡುವೆ ಕೋಲುಗಳು, ತಂತಿಗಳು ಮತ್ತು ಆಧಾರಗಳನ್ನು ಶುಚಿಗೊಳಿಸಿ.",
            "ನರ್ಸರಿ ಪ್ರದೇಶದಿಂದ ದೂರದಲ್ಲಿ ಸಸ್ಯ ತ್ಯಾಜ್ಯವನ್ನು ವಿಲೇವಾರಿ ಮಾಡಿ.",
        ],
        caution_en="Common in high humidity. Seek local extension guidance for cultivar resistance and integrated management.",
        caution_kn="ಹೆಚ್ಚು ತೇವಾಂಶದಲ್ಲಿ ಇದು ಸಾಮಾನ್ಯ. ನಿರೋಧಕ ತಳಿಗಳು ಮತ್ತು ನಿರ್ವಹಣೆಗೆ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    ),
    "Tomato___healthy": DiseaseInfo(
        class_key="Tomato___healthy",
        crop_en="Tomato",
        crop_kn="ಟೊಮ್ಯಾಟೊ (Tomato)",
        disease_en="Healthy leaf",
        disease_kn="ಆರೋಗ್ಯಕರ ಎಲೆ (Healthy leaf)",
        is_healthy=True,
        pathogen_type_en="No pathogen detected",
        pathogen_type_kn="ಯಾವುದೇ ರೋಗ ಕಂಡುಬಂದಿಲ್ಲ",
        causal_agent="Healthy plant tissue",
        severity_risk="Low / Healthy",
        symptoms_en=[
            "Uniform vibrant green leaf lamina without necrotic spots or yellow halos.",
            "No visible powdery, cottony, or water-soaked lesions.",
            "Leaf surface and veins appear structurally firm and intact.",
        ],
        symptoms_kn=[
            "ಕಲೆಗಳು ಅಥವಾ ಹಳದಿ ವಲಯಗಳಿಲ್ಲದ ಏಕರೂಪದ ಹಸಿರು ಎಲೆ.",
            "ಬೂಷ್ಟು, ಕೊಳೆತ ಅಥವಾ ನೀರು ಕುಡಿದಂತಹ ಕಲೆಗಳು ಕಂಡುಬರುತ್ತಿಲ್ಲ.",
            "ಎಲೆಯ ಮೇಲ್ಮೈ ಮತ್ತು ನರಗಳು ಆರೋಗ್ಯಕರವಾಗಿವೆ.",
        ],
        prevention_en=[
            "Continue balanced nutrition, regular root-zone watering, and good plant spacing.",
            "Inspect lower leaves weekly so early symptoms are caught quickly.",
            "Avoid unnecessary pesticide sprays on healthy crops.",
        ],
        prevention_kn=[
            "ಸಮತೋಲಿತ ಪೋಷಕಾಂಶಗಳು, ನಿಯಮಿತ ಬುಡದ ನೀರಾವರಿ ಮತ್ತು ಸೂಕ್ತ ಅಂತರವನ್ನು ಮುಂದುವರಿಸಿ.",
            "ಆರಂಭಿಕ ಲಕ್ಷಣಗಳನ್ನು ಗುರುತಿಸಲು ವಾರಕ್ಕೊಮ್ಮೆ ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
            "ಆರೋಗ್ಯಕರ ಬೆಳೆಗಳಿಗೆ ಅನಗತ್ಯ ಕೀಟನಾಶಕ/ಶಿಲೀಂಧ್ರನಾಶಕ ಸಿಂಪಡಿಸಬೇಡಿ.",
        ],
        sanitation_en=[
            "Keep field borders weed-free to reduce pest reservoirs.",
            "Maintain clean tools and record periodic scans to track plant health.",
        ],
        sanitation_kn=[
            "ಕೀಟಗಳ ಆಶ್ರಯ ತಪ್ಪಿಸಲು ಬದುವಿನ ಕಳೆಗಳನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ.",
            "ಉಪಕರಣಗಳನ್ನು ಸ್ವಚ್ಛವಾಗಿರಿಸಿ ಮತ್ತು ಕಾಲಕಾಲಕ್ಕೆ ಎಲೆಗಳ ಚಿತ್ರಗಳನ್ನು ದಾಖಲಿಸಿ.",
        ],
        caution_en="Leaf appears visually healthy in this photograph. Continue routine scouting across the whole plant.",
        caution_kn="ಈ ಚಿತ್ರದಲ್ಲಿ ಎಲೆ ಆರೋಗ್ಯಕರವಾಗಿ ಕಾಣುತ್ತಿದೆ. ಇಡೀ ಸಸ್ಯವನ್ನು ನಿಯಮಿತವಾಗಿ ಗಮನಿಸುತ್ತಿರಿ.",
    ),
    "Potato___Early_blight": DiseaseInfo(
        class_key="Potato___Early_blight",
        crop_en="Potato",
        crop_kn="ಆಲೂಗಡ್ಡೆ (Potato)",
        disease_en="Early blight",
        disease_kn="ಆರಂಭಿಕ ಅಂಗಮಾರಿ ರೋಗ (Early blight)",
        is_healthy=False,
        pathogen_type_en="Fungal infection",
        pathogen_type_kn="ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal)",
        causal_agent="Alternaria solani",
        severity_risk="Moderate",
        symptoms_en=[
            "Dark brown dry spots with concentric rings bounded by leaf veins.",
            "Yellowing around older lower leaves before spreading upward.",
            "Early defoliation that can reduce tuber sizing if unchecked.",
        ],
        symptoms_kn=[
            "ಎಲೆಯ ನರಗಳ ನಡುವೆ ವೃತ್ತಾಕಾರದ ಉಂಗುರಗಳಿರುವ ಕಡು ಕಂದು ಒಣ ಕಲೆಗಳು.",
            "ಮೇಲ್ಭಾಗಕ್ಕೆ ಹರಡುವ ಮೊದಲು ಹಳೆಯ ಕೆಳಗಿನ ಎಲೆಗಳು ಹಳದಿಯಾಗುತ್ತವೆ.",
            "ನಿರ್ಲಕ್ಷಿಸಿದರೆ ಎಲೆಗಳು ಉದುರಿ ಗಡ್ಡೆಗಳ ಗಾತ್ರ ಕಡಿಮೆಯಾಗಬಹುದು.",
        ],
        prevention_en=[
            "Maintain adequate nitrogen and potassium fertility to keep plants vigorous.",
            "Irrigate in the morning and avoid prolonged leaf wetness.",
            "Practice a 3-year crop rotation avoiding tomato and brinjal/eggplant.",
        ],
        prevention_kn=[
            "ಗಿಡಗಳು ಬಲಿಷ್ಠವಾಗಿರಲು ಸೂಕ್ತ ನೈಟ್ರೋಜನ್ ಮತ್ತು ಪೊಟ್ಯಾಸಿಯಮ್ ಪೋಷಣೆ ನೀಡಿ.",
            "ಬೆಳಿಗ್ಗೆ ನೀರು ಹಾಯಿಸಿ ಮತ್ತು ಎಲೆಗಳು ದೀರ್ಘಕಾಲ ಒದ್ದೆಯಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
            "ಟೊಮ್ಯಾಟೊ ಮತ್ತು ಬದನೆ ಹೊರತುಪಡಿಸಿ 3 ವರ್ಷಗಳ ಬೆಳೆ ಪರಿವರ್ತನೆ ಅನುಸರಿಸಿ.",
        ],
        sanitation_en=[
            "Remove infected haulms/debris after harvest rather than leaving them in soil.",
            "Plant certified healthy seed tubers without surface lesions.",
        ],
        sanitation_kn=[
            "ಕೊಯ್ಲಿನ ನಂತರ ಸೋಂಕಿತ ಬಳ್ಳಿ ಮತ್ತು ತ್ಯಾಜ್ಯವನ್ನು ಮಣ್ಣಿನಲ್ಲಿ ಬಿಡದೆ ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
            "ರೋಗಮುಕ್ತ ಪ್ರಮಾಣೀಕೃತ ಬೀಜದ ಆಲೂಗಡ್ಡೆಗಳನ್ನು ಮಾತ್ರ ನಾಟಿ ಮಾಡಿ.",
        ],
        caution_en="Preliminary identification only. Confirm with a local agronomy expert before chemical application.",
        caution_kn="ಇದು ಪ್ರಾಥಮಿಕ ಗುರುತಿಸುವಿಕೆ ಮಾತ್ರ. ರಾಸಾಯನಿಕ ಬಳಕೆಗೆ ಮುನ್ನ ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    ),
    "Potato___Late_blight": DiseaseInfo(
        class_key="Potato___Late_blight",
        crop_en="Potato",
        crop_kn="ಆಲೂಗಡ್ಡೆ (Potato)",
        disease_en="Late blight",
        disease_kn="ತಡವಾದ ಅಂಗಮಾರಿ ರೋಗ (Late blight)",
        is_healthy=False,
        pathogen_type_en="Oomycete (water mold) infection",
        pathogen_type_kn="ಜಲ-ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Oomycete)",
        causal_agent="Phytophthora infestans",
        severity_risk="High (Urgent attention)",
        symptoms_en=[
            "Water-soaked dark greenish-black blotches on leaf tips and margins.",
            "White downy sporulation ring on the underside during cool, damp mornings.",
            "Distinctive musty odor and rapid blackening of stems in severe outbreaks.",
        ],
        symptoms_kn=[
            "ಎಲೆಯ ತುದಿ ಮತ್ತು ಅಂಚುಗಳಲ್ಲಿ ನೀರು ಕುಡಿದಂತಹ ಕಡು ಹಸಿರು-ಕಪ್ಪು ಮಚ್ಚೆಗಳು.",
            "ತಂಪಾದ ತೇವಾಂಶದ ಬೆಳಿಗ್ಗೆ ಎಲೆಯ ಕೆಳಭಾಗದಲ್ಲಿ ಬಿಳಿ ಬೂಷ್ಟು ಉಂಗುರ ಕಾಣಿಸುತ್ತದೆ.",
            "ತೀವ್ರವಾದಾಗ ಕಾಂಡಗಳು ವೇಗವಾಗಿ ಕಪ್ಪಾಗಿ ಕೆಟ್ಟ ವಾಸನೆ ಬರಬಹುದು.",
        ],
        prevention_en=[
            "Use disease-free certified seed tubers and hill up soil well around stems.",
            "Ensure rapid field drainage and avoid excessive evening irrigation.",
            "Scout regularly when night temperatures are cool with high humidity or fog.",
        ],
        prevention_kn=[
            "ಪ್ರಮಾಣೀಕೃತ ರೋಗಮುಕ್ತ ಬೀಜದ ಗಡ್ಡೆಗಳನ್ನು ಬಳಸಿ ಮತ್ತು ಬುಡಕ್ಕೆ ಚೆನ್ನಾಗಿ ಮಣ್ಣು ಏರಿಸಿ.",
            "ಒಳಚರಂಡಿ ಸರಾಗವಾಗಿರುವಂತೆ ನೋಡಿಕೊಳ್ಳಿ ಮತ್ತು ಸಂಜೆ ಹೆಚ್ಚು ನೀರು ಹಾಯಿಸಬೇಡಿ.",
            "ತಂಪಾದ ರಾತ್ರಿ ಮತ್ತು ಮಂಜು/ತೇವಾಂಶ ಹೆಚ್ಚಿದ್ದಾಗ ಪ್ರತಿದಿನ ಬೆಳೆ ಪರಿಶೀಲಿಸಿ.",
        ],
        sanitation_en=[
            "Destroy cull piles of discarded potatoes away from fields and water sources.",
            "Uproot and bury or bag early infection hotspots immediately.",
        ],
        sanitation_kn=[
            "ಕೆಟ್ಟ ಆಲೂಗಡ್ಡೆ ರಾಶಿಗಳನ್ನು ಜಮೀನು ಮತ್ತು ನೀರಿನ ಮೂಲಗಳಿಂದ ದೂರ ನಾಶಪಡಿಸಿ.",
            "ಆರಂಭಿಕ ಸೋಂಕಿತ ಗಿಡಗಳನ್ನು ತಕ್ಷಣ ಕಿತ್ತು ಹೂತುಹಾಕಿ ಅಥವಾ ಚೀಲದಲ್ಲಿ ಸುರಕ್ಷಿತವಾಗಿ ತೆಗೆಯಿರಿ.",
        ],
        caution_en="Late blight can destroy a potato crop within days under cool wet weather. Contact an Agricultural Extension Officer immediately.",
        caution_kn="ತಂಪು ತೇವ ಹವಾಮಾನದಲ್ಲಿ ಈ ರೋಗ ಕೆಲವೇ ದಿನಗಳಲ್ಲಿ ಬೆಳೆಯನ್ನು ನಾಶಮಾಡಬಹುದು. ತಕ್ಷಣ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    ),
    "Potato___healthy": DiseaseInfo(
        class_key="Potato___healthy",
        crop_en="Potato",
        crop_kn="ಆಲೂಗಡ್ಡೆ (Potato)",
        disease_en="Healthy leaf",
        disease_kn="ಆರೋಗ್ಯಕರ ಎಲೆ (Healthy leaf)",
        is_healthy=True,
        pathogen_type_en="No pathogen detected",
        pathogen_type_kn="ಯಾವುದೇ ರೋಗ ಕಂಡುಬಂದಿಲ್ಲ",
        causal_agent="Healthy plant tissue",
        severity_risk="Low / Healthy",
        symptoms_en=[
            "Clean green compound leaflets with no blighted margins or concentric spots.",
            "Healthy leaf turgor and clear vein structure.",
        ],
        symptoms_kn=[
            "ಅಂಚು ಕೊಳೆಯದ ಅಥವಾ ಕಲೆಗಳಿಲ್ಲದ ಶುದ್ಧ ಹಸಿರು ಎಲೆಗಳು.",
            "ಆರೋಗ್ಯಕರ ಎಲೆಯ ರಚನೆ ಮತ್ತು ಸ್ಪಷ್ಟ ನರಗಳು.",
        ],
        prevention_en=[
            "Keep ridges well-earthed up to protect developing tubers from sunlight and spores.",
            "Continue balanced irrigation without waterlogging.",
        ],
        prevention_kn=[
            "ಗಡ್ಡೆಗಳನ್ನು ಬಿಸಿಲು ಮತ್ತು ಸೋಂಕಿನಿಂದ ರಕ್ಷಿಸಲು ಬುಡಕ್ಕೆ ಮಣ್ಣು ಏರಿಸುತ್ತಿರಿ.",
            "ನೀರು ನಿಲ್ಲದಂತೆ ಸಮತೋಲಿತ ನೀರಾವರಿ ಮುಂದುವರಿಸಿ.",
        ],
        sanitation_en=[
            "Keep weeds under control and inspect fields after rain events.",
        ],
        sanitation_kn=[
            "ಕಳೆಗಳನ್ನು ನಿಯಂತ್ರಿಸಿ ಮತ್ತು ಮಳೆಯ ನಂತರ ಜಮೀನನ್ನು ಪರಿಶೀಲಿಸಿ.",
        ],
        caution_en="No visible disease indicators in this image. Continue regular field monitoring.",
        caution_kn="ಈ ಚಿತ್ರದಲ್ಲಿ ಯಾವುದೇ ರೋಗದ ಲಕ್ಷಣಗಳಿಲ್ಲ. ನಿಯಮಿತ ಪರಿಶೀಲನೆ ಮುಂದುವರಿಸಿ.",
    ),
    "Corn___Common_rust": DiseaseInfo(
        class_key="Corn___Common_rust",
        crop_en="Corn (Maize)",
        crop_kn="ಮೆಕ್ಕೆಜೋಳ (Corn / Maize)",
        disease_en="Common rust",
        disease_kn="ಸಾಮಾನ್ಯ ತುಕ್ಕು ರೋಗ (Common rust)",
        is_healthy=False,
        pathogen_type_en="Fungal infection",
        pathogen_type_kn="ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal)",
        causal_agent="Puccinia sorghi",
        severity_risk="Moderate",
        symptoms_en=[
            "Small, elongated cinnamon-brown pustules scattered on both upper and lower leaf surfaces.",
            "Pustules rupture through the leaf epidermis and release powdery rust-colored spores.",
            "Surrounding leaf tissue may yellow or dry out when pustules are dense.",
        ],
        symptoms_kn=[
            "ಎಲೆಯ ಮೇಲ್ಭಾಗ ಮತ್ತು ಕೆಳಭಾಗ ಎರಡರಲ್ಲೂ ಸಣ್ಣ ದಾಲ್ಚಿನ್ನಿ-ಕಂದು ಬಣ್ಣದ ಉಬ್ಬು ಚುಕ್ಕೆಗಳು.",
            "ಚುಕ್ಕೆಗಳು ಒಡೆದು ತುಕ್ಕು ಬಣ್ಣದ ಪುಡಿಯಂತಹ ಬೀಜಕಗಳನ್ನು ಹೊರಹಾಕುತ್ತವೆ.",
            "ಚುಕ್ಕೆಗಳು ಹೆಚ್ಚಾದಾಗ ಸುತ್ತಮುತ್ತಲಿನ ಎಲೆ ಹಳದಿಯಾಗಿ ಒಣಗಬಹುದು.",
        ],
        prevention_en=[
            "Select locally recommended rust-tolerant maize hybrids for future plantings.",
            "Avoid overly late planting when cool humid conditions favor rust buildup.",
            "Maintain balanced soil fertility to support plant tolerance.",
        ],
        prevention_kn=[
            "ಮುಂದಿನ ಬಿತ್ತನೆಗೆ ಸ್ಥಳೀಯವಾಗಿ ಶಿಫಾರಸು ಮಾಡಿದ ತುಕ್ಕು-ನಿರೋಧಕ ಮೆಕ್ಕೆಜೋಳ ತಳಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
            "ತಂಪು ತೇವಾಂಶದ ಹವಾಮಾನ ತಪ್ಪಿಸಲು ತಡವಾಗಿ ಬಿತ್ತನೆ ಮಾಡುವುದನ್ನು ಕಡಿಮೆ ಮಾಡಿ.",
            "ಸಸ್ಯದ ರೋಗನಿರೋಧಕ ಶಕ್ತಿಗಾಗಿ ಸಮತೋಲಿತ ಮಣ್ಣಿನ ಫಲವತ್ತತೆ ಕಾಪಾಡಿ.",
        ],
        sanitation_en=[
            "Plow down or remove heavily infected maize stover after harvest.",
            "Monitor nearby sweet corn or volunteer maize plants.",
        ],
        sanitation_kn=[
            "ಕೊಯ್ಲಿನ ನಂತರ ಸೋಂಕಿತ ಮೆಕ್ಕೆಜೋಳದ ದಂಟುಗಳನ್ನು ಮಣ್ಣಿನಲ್ಲಿ ಉಳುಮೆ ಮಾಡಿ ಅಥವಾ ತೆಗೆಯಿರಿ.",
            "ಹತ್ತಿರದ ಸ್ವೀಟ್ ಕಾರ್ನ್ ಮತ್ತು ಸ್ವಯಂಸೇವಕ ಗಿಡಗಳನ್ನು ಗಮನಿಸಿ.",
        ],
        caution_en="Mild rust often does not require spraying on tolerant hybrids. Check economic thresholds with an extension officer.",
        caution_kn="ನಿರೋಧಕ ತಳಿಗಳಲ್ಲಿ ಸೌಮ್ಯ ತುಕ್ಕು ರೋಗಕ್ಕೆ ಸಿಂಪಡಣೆ ಬೇಕಾಗುವುದಿಲ್ಲ. ಕೃಷಿ ಅಧಿಕಾರಿಯೊಂದಿಗೆ ಆರ್ಥಿಕ ಮಿತಿ ಪರಿಶೀಲಿಸಿ.",
    ),
    "Corn___Northern_Leaf_Blight": DiseaseInfo(
        class_key="Corn___Northern_Leaf_Blight",
        crop_en="Corn (Maize)",
        crop_kn="ಮೆಕ್ಕೆಜೋಳ (Corn / Maize)",
        disease_en="Northern leaf blight",
        disease_kn="ಉತ್ತರ ಎಲೆ ಅಂಗಮಾರಿ (Northern leaf blight)",
        is_healthy=False,
        pathogen_type_en="Fungal infection",
        pathogen_type_kn="ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal)",
        causal_agent="Exserohilum turcicum",
        severity_risk="Moderate to High",
        symptoms_en=[
            "Long, cigar-shaped (elliptical) grayish-green to tan lesions (2.5–15 cm) along the leaf.",
            "Lesions start on lower leaves and coalesce into large blighted areas moving upward.",
            "Dark smoky spore dust may appear on lesions in humid conditions.",
        ],
        symptoms_kn=[
            "ಎಲೆಯ ಉದ್ದಕ್ಕೂ ಸಿಗಾರ್ ಆಕಾರದ ಬೂದು-ಹಸಿರು ಅಥವಾ ಕಂದು-ಹಳದಿ ದೊಡ್ಡ ಮಚ್ಚೆಗಳು (2.5–15 ಸೆಂ.ಮೀ).",
            "ಕೆಳಗಿನ ಎಲೆಗಳಿಂದ ಪ್ರಾರಂಭವಾಗಿ ಮೇಲ್ಭಾಗದ ಎಲೆಗಳಿಗೆ ಒಂದಾಗಿ ಹರಡುತ್ತದೆ.",
            "ತೇವಾಂಶ ಹೆಚ್ಚಿದ್ದಾಗ ಕಲೆಗಳ ಮೇಲೆ ಕಪ್ಪು ಬೂದು ಪುಡಿ ಕಾಣಿಸಬಹುದು.",
        ],
        prevention_en=[
            "Use resistant maize hybrids suited to your agro-climatic zone.",
            "Rotate maize with legumes or oilseeds for 1–2 years to break residue carryover.",
            "Ensure balanced potassium nutrition and avoid excessive plant density.",
        ],
        prevention_kn=[
            "ನಿಮ್ಮ ಪ್ರದೇಶಕ್ಕೆ ಸೂಕ್ತವಾದ ರೋಗನಿರೋಧಕ ಮೆಕ್ಕೆಜೋಳ ತಳಿಗಳನ್ನು ಬಳಸಿ.",
            "ರೋಗದ ಉಳಿಕೆ ತಪ್ಪಿಸಲು 1–2 ವರ್ಷ ದ್ವಿದಳ ಧಾನ್ಯ ಅಥವಾ ಎಣ್ಣೆಕಾಳು ಬೆಳೆಗಳೊಂದಿಗೆ ಪರಿವರ್ತನೆ ಮಾಡಿ.",
            "ಸಮತೋಲಿತ ಪೊಟ್ಯಾಸಿಯಮ್ ಪೋಷಣೆ ನೀಡಿ ಮತ್ತು ಗಿಡಗಳ ದಟ್ಟಣೆಯನ್ನು ತಪ್ಪಿಸಿ.",
        ],
        sanitation_en=[
            "Incorporate or remove infected crop residue after harvest.",
            "Control grassy weeds that may harbor secondary inoculum.",
        ],
        sanitation_kn=[
            "ಕೊಯ್ಲಿನ ನಂತರ ಸೋಂಕಿತ ಬೆಳೆ ತ್ಯಾಜ್ಯವನ್ನು ತೆಗೆಯಿರಿ ಅಥವಾ ಆಳವಾಗಿ ಉಳುಮೆ ಮಾಡಿ.",
            "ಹುಲ್ಲಿನ ಕಳೆಗಳನ್ನು ನಿಯಂತ್ರಿಸಿ.",
        ],
        caution_en="Significant blight before silking can impact grain fill. Consult an agricultural specialist for field-level advice.",
        caution_kn="ತೆನೆ ಬರುವ ಮುನ್ನ ರೋಗ ಹೆಚ್ಚಾದರೆ ಕಾಳು ಕಟ್ಟುವಿಕೆಗೆ ತೊಂದರೆಯಾಗುತ್ತದೆ. ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    ),
    "Corn___Cercospora_leaf_spot": DiseaseInfo(
        class_key="Corn___Cercospora_leaf_spot",
        crop_en="Corn (Maize)",
        crop_kn="ಮೆಕ್ಕೆಜೋಳ (Corn / Maize)",
        disease_en="Cercospora leaf spot (Gray leaf spot)",
        disease_kn="ಸೆರ್ಕೋಸ್ಪೊರಾ ಬೂದು ಎಲೆ ಚುಕ್ಕೆ ರೋಗ (Cercospora leaf spot)",
        is_healthy=False,
        pathogen_type_en="Fungal infection",
        pathogen_type_kn="ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal)",
        causal_agent="Cercospora zeae-maydis",
        severity_risk="Moderate to High",
        symptoms_en=[
            "Narrow rectangular tan to gray lesions sharply bounded by parallel leaf veins.",
            "Lesions elongate into matchstick-like stripes that turn gray under high humidity.",
            "Severe infection causes premature blighting of upper leaves and weak stalks.",
        ],
        symptoms_kn=[
            "ಎಲೆಯ ಸಮಾನಾಂತರ ನರಗಳಿಂದ ಸೀಮಿತಗೊಂಡ ಕಿರಿದಾದ ಆಯತಾಕಾರದ ಕಂದು-ಬೂದು ಕಲೆಗಳು.",
            "ತೇವಾಂಶದಲ್ಲಿ ಕಡ್ಡಿಯಂತಹ ಪಟ್ಟೆಗಳಾಗಿ ಬೂದು ಬಣ್ಣಕ್ಕೆ ತಿರುಗುತ್ತವೆ.",
            "ತೀವ್ರ ಸೋಂಕಿನಿಂದ ಮೇಲಿನ ಎಲೆಗಳು ಒಣಗಿ ದಂಟು ದುರ್ಬಲವಾಗಬಹುದು.",
        ],
        prevention_en=[
            "Plant hybrids rated with high tolerance to Gray Leaf Spot.",
            "Rotate continuous maize fields with soybean, groundnut, or pulses.",
            "Improve airflow across dense stands and avoid prolonged overhead wetting.",
        ],
        prevention_kn=[
            "ಬೂದು ಎಲೆ ಚುಕ್ಕೆ ರೋಗ ನಿರೋಧಕ ತಳಿಗಳನ್ನು ಬಿತ್ತನೆ ಮಾಡಿ.",
            "ನಿರಂತರ ಮೆಕ್ಕೆಜೋಳದ ಬದಲು ಸೋಯಾಬೀನ್, ಶೇಂಗಾ ಅಥವಾ ದ್ವಿದಳ ಧಾನ್ಯ ಬೆಳೆಯಿರಿ.",
            "ಬೆಳೆಯಲ್ಲಿ ಗಾಳಿಯ ಸಂಚಾರ ಹೆಚ್ಚಿಸಿ ಮತ್ತು ದೀರ್ಘ ತೇವಾಂಶ ತಪ್ಪಿಸಿ.",
        ],
        sanitation_en=[
            "Bury or clear infected maize residue in continuous-corn plots.",
            "Keep records of affected field blocks for next season's hybrid planning.",
        ],
        sanitation_kn=[
            "ಸೋಂಕಿತ ಮೆಕ್ಕೆಜೋಳದ ತ್ಯಾಜ್ಯವನ್ನು ಮಣ್ಣಿನಲ್ಲಿ ಹೂಳಿ ಅಥವಾ ಜಮೀನಿನಿಂದ ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
            "ಮುಂದಿನ ಹಂಗಾಮಿನ ತಳಿ ಆಯ್ಕೆಗಾಗಿ ಬಾಧಿತ ಭಾಗಗಳ ದಾಖಲೆ ಇರಿಸಿ.",
        ],
        caution_en="Distinguishing Gray Leaf Spot from Northern Leaf Blight helps target management. Verify with a local agronomist.",
        caution_kn="ಈ ರೋಗವನ್ನು ಇತರ ಎಲೆ ಅಂಗಮಾರಿಯಿಂದ ಪ್ರತ್ಯೇಕಿಸಿ ಗುರುತಿಸುವುದು ಮುಖ್ಯ. ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರಿಂದ ದೃಢೀಕರಿಸಿ.",
    ),
    "Corn___healthy": DiseaseInfo(
        class_key="Corn___healthy",
        crop_en="Corn (Maize)",
        crop_kn="ಮೆಕ್ಕೆಜೋಳ (Corn / Maize)",
        disease_en="Healthy leaf",
        disease_kn="ಆರೋಗ್ಯಕರ ಎಲೆ (Healthy leaf)",
        is_healthy=True,
        pathogen_type_en="No pathogen detected",
        pathogen_type_kn="ಯಾವುದೇ ರೋಗ ಕಂಡುಬಂದಿಲ್ಲ",
        causal_agent="Healthy plant tissue",
        severity_risk="Low / Healthy",
        symptoms_en=[
            "Rich green maize leaf blade with clear parallel venation and no pustules or rectangular lesions.",
            "Intact leaf margins with no chlorotic striping.",
        ],
        symptoms_kn=[
            "ಸಮಾನಾಂತರ ನರಗಳುಳ್ಳ ಗಾಢ ಹಸಿರು ಎಲೆ; ತುಕ್ಕು ಅಥವಾ ಆಯತಾಕಾರದ ಕಲೆಗಳಿಲ್ಲ.",
            "ಹಳದಿ ಪಟ್ಟೆಗಳಿಲ್ಲದ ಆರೋಗ್ಯಕರ ಎಲೆಯ ಅಂಚುಗಳು.",
        ],
        prevention_en=[
            "Continue balanced nutrition, timely weeding, and moisture management during tasseling.",
            "Skip preventive chemical sprays unless local pest advisories indicate risk.",
        ],
        prevention_kn=[
            "ಹೂ ಬಿಡುವ ಹಂತದಲ್ಲಿ ಸಮತೋಲಿತ ಗೊಬ್ಬರ, ಕಳೆ ನಿಯಂತ್ರಣ ಮತ್ತು ನೀರು ನಿರ್ವಹಣೆ ಮುಂದುವರಿಸಿ.",
            "ಅವಶ್ಯಕತೆ ಇಲ್ಲದೆ ರಾಸಾಯನಿಕ ಸಿಂಪಡಣೆ ಮಾಡಬೇಡಿ.",
        ],
        sanitation_en=[
            "Continue periodic monitoring from lower canopy upward.",
        ],
        sanitation_kn=[
            "ಕೆಳಗಿನ ಎಲೆಗಳಿಂದ ಮೇಲ್ಭಾಗದವರೆಗೆ ನಿಯಮಿತ ಪರಿಶೀಲನೆ ಮುಂದುವರಿಸಿ.",
        ],
        caution_en="Leaf looks healthy. Keep monitoring during humid spells.",
        caution_kn="ಎಲೆ ಆರೋಗ್ಯಕರವಾಗಿ ಕಾಣುತ್ತಿದೆ. ಮಳೆ/ತೇವಾಂಶದ ಸಮಯದಲ್ಲಿ ಗಮನಿಸುತ್ತಿರಿ.",
    ),
}

CROP_GROUPS: dict[str, list[str]] = {
    "Tomato": [
        "Tomato___Early_blight",
        "Tomato___Late_blight",
        "Tomato___Bacterial_spot",
        "Tomato___Leaf_mold",
        "Tomato___healthy",
    ],
    "Potato": [
        "Potato___Early_blight",
        "Potato___Late_blight",
        "Potato___healthy",
    ],
    "Corn (Maize)": [
        "Corn___Common_rust",
        "Corn___Northern_Leaf_Blight",
        "Corn___Cercospora_leaf_spot",
        "Corn___healthy",
    ],
}

ALL_CLASS_KEYS: list[str] = [k for keys in CROP_GROUPS.values() for k in keys]
