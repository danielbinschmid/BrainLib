<template>
    <v-container class="main-container">
        <configure-template v-if="loaded"
        :meta_nodes="meta_nodes"
        :freeze="freeze"
        :pipeline_config_set= "pipeline_config_set"
        @execute="executePipeline" />
        <div v-if="!loaded">
            loading..
        </div>
    </v-container>
</template>



<script lang="ts">
import Vue from "vue";
import { Component, Watch, Prop } from "vue-property-decorator";
import ConfigureTemplate from "../components/pipeline-configuration/ConfigureTemplate.vue";
import {ConfigType } from '@/data/ConfigData';
import {MetaNode, ConfigParam } from '@/data/ConfigData';
import * as api from "@/data/api";
import { getMetaPipelineConfigSchema } from "@/api";
@Component({
    name: "Configure",
    components:  {
        ConfigureTemplate
    },
})


export default class Configure extends Vue {
    //dummy test values
    //@Prop()
    //private pipelineId!: string;
    private pipelineId = "pipeline";

    @Prop()
    private pipeline_config_set: api.MetaPipelineConfigSet | undefined = undefined;

    private freeze = false;

    private loaded = false;
    private meta_nodes: MetaNode[] =  []


    convertToMetaNodeList(pipeline_schema: api.MetaPipelineConfigSchema): void {
        for (let node_schema of pipeline_schema.metaNodeConfigSchemas) {
            let params: ConfigParam[] = []
            
            for (let param_id of Object.keys(node_schema.configSchema)){
                let converted_type: ConfigType;
                switch(node_schema.configSchema[param_id].type) { 
                    case "int": { 
                        converted_type = ConfigType.INT
                        break; 
                    } 
                    case "str": {
                        converted_type = ConfigType.STRING
                        break;
                    } 
                    case "float": { 
                        converted_type = ConfigType.FLOAT
                        break;
                    } 
                    case "bool": { 
                        converted_type = ConfigType.BOOL
                        break; 
                    } 
                    case "List[int]": { 
                        converted_type = ConfigType.INT_LIST
                        break; 
                    } 
                    case "List[str]": {
                        converted_type = ConfigType.STRING_LIST
                        break;
                    } 
                    case "List[float]": { 
                        converted_type = ConfigType.FLOAT_LIST
                        break;
                    } 
                    case "List[bool]": { 
                        converted_type = ConfigType.BOOL_LIST
                        break; 
                    } 
                    default: { 
                        //TODO: raise error
                        console.log("ERROR: type not specified.")
                        converted_type = ConfigType.BOOL
                    } 
                }    
                params.push({param_id: node_schema.configSchema[param_id].identifier, type: converted_type, default_value: node_schema.configSchema[param_id].defaultValue})
            }
            this.meta_nodes.push({id:node_schema.id, params: params})
        }
    }

    async mounted(): Promise<void> {
        const schema = await getMetaPipelineConfigSchema(this.pipelineId);
        if (schema != undefined) {
            this.convertToMetaNodeList(schema);
            
        }else{
            console.log("dummy values");
            //dummy values
            let dummyPipelineConfigSchema: api.MetaPipelineConfigSchema = {metaNodeConfigSchemas: [
                    {
                        id:"Hello1",
                        configSchema: {"x": {identifier: "x", type: "int"},
                            "y": {identifier: "y", type: "float", defaultValue: 0.1},
                            "z": {identifier: "z", type: "bool", defaultValue: true},
                            "t list": {identifier: "t list", type: "List[str]", defaultValue: ["a", "b"]}
                        }
                    },

                    {
                        id:"world2",
                        configSchema: {"x": {identifier: "x", type: "int"},
                            "y": {identifier: "y", type: "float", defaultValue: 0.1},
                            "z": {identifier: "z", type: "str"},
                            "t list": {identifier: "t list", type: "List[bool]"}
                        }
                    }
                ]
            }
            this.convertToMetaNodeList(dummyPipelineConfigSchema);
        }
        this.loaded = true;
    }  

    executePipeline(configSet: api.MetaPipelineConfigSet): void {
        console.log("runqq")
        console.log(configSet);
        this.$emit("execute", configSet);

    }

}
</script>