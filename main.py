from brainlib import *
from brainlib.pipeline import *
import random

from brainlib.pipeline import ResultAcceptor

instance = BrainLib(Config(start_webserver=False, log_webserver=True, host="0.0.0.0"))


@instance.generate_node_schema
def single_node(res: ResultAcceptor) -> None:
    vsas = ["BSC", "MAPI"]
    dimensions = [10000, 5000]
    encodings = ["n-gram", "HoloGN"]
    languages = ["Japanese", "Korean"]

    for vsa in vsas:
        vsa_res = res.with_key(vsa=vsa)
        for dimension in dimensions:
            dim_res = vsa_res.with_key(dimension=dimension)
            for encoding in encodings:
                enc_res = dim_res.with_key(encoding=encoding)
                for truth_language in languages:
                    truth_lang_res = enc_res.with_key(gold_truth_lang=truth_language)
                    for estimated_language in languages:
                        est_lang_res = truth_lang_res.with_key(
                            estimated_lang=estimated_language
                        )
                        if encoding == "n-gram":
                            est_lang_res = est_lang_res.with_key(n_gram=2)
                        est_lang_res.add_result(
                            classification_acc=random.random(),
                            classification_hits=random.randint(0, 12000),
                        )
                enc_res.add_result(task_exec_time=random.random() * 60)


instance.register_pipeline(
    pipeline := MetaPipeline(
        "test", [meta_node := MetaNode("meta_node_1", Node("node_1", single_node))]
    )

)
instance.execute_pipeline(
    "test_execution",
    InstanceMetaPipelineConfig(pipeline, [InstanceMetaNodeConfig(meta_node, {})]),
)

instance.start_webserver()