<template>
    <v-container class="main-container">
        <configure-template
        :meta_nodes="meta_nodes" />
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
    @Prop()
    private pipelineId!: string;

    private meta_pipeline_config_schema!: api.MetaPipelineConfigSchema;

    async mounted(): Promise<void> {
        const schema = await getMetaPipelineConfigSchema(this.pipelineId);
        if (schema != undefined) {
            this.meta_pipeline_config_schema = schema;

            for (let node_schema of schema.metaNodeConfigSchemas) {
                //TODO
                console.log("todo");
            }
        }

    }  


    private meta_nodes: MetaNode[] = [
        {id:"Hello1", params: [
                {
                    type: ConfigType.INT,
                    param_id: "x"
                },
                {
                    type: ConfigType.FLOAT,
                    param_id: "y",
                    default_value: 0.1
                },
                {
                    type: ConfigType.BOOL,
                    param_id: "z",
                    default_value: true
                },
                {
                    type: ConfigType.BOOL_LIST,
                    param_id: "z list",
                    default_value: [true, false]
                }
            ]
        },

        {id:"world2", params: [
                {
                    type: ConfigType.INT,
                    param_id: "x",
                    default_value: 3
                },
                {
                    type: ConfigType.FLOAT,
                    param_id: "y",
                    default_value: 0.1
                },
                {
                    type: ConfigType.BOOL,
                    param_id: "z",
                    default_value: true
                },
                {
                    type: ConfigType.BOOL_LIST,
                    param_id: "z list"
                }
            ]
        },
        ]


}
</script>
