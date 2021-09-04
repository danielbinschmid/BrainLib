<template>
    <v-container class="main-container">
        <configure-template
        :meta_nodes="meta_nodes" />
    </v-container>
</template>



<script lang="ts">
import Vue from "vue";
import { Component, Watch } from "vue-property-decorator";
import ConfigureTemplate from "../components/pipeline-configuration/ConfigureTemplate.vue";
import {ConfigType } from '@/data/AdapterData';
import {MetaNode, ConfigParam } from '@/data/ConfigData';
@Component({
    name: "Configure",
    components:  {
        ConfigureTemplate
    },
})


export default class Configure extends Vue {
    private meta_nodes: MetaNode[] = [
        {id:"Hello1", params: [
                {
                    type: ConfigType.INT,
                    param_id: "x",
                    default_value: "3"
                },
                {
                    type: ConfigType.FLOAT,
                    param_id: "y",
                    default_value: "0.1"
                },
                {
                    type: ConfigType.BOOL,
                    param_id: "z",
                    default_value: "T"
                },
                {
                    type: ConfigType.BOOL_LIST,
                    param_id: "z list",
                    default_value: "T, F"
                }
            ]
        },

        {id:"world2", params: [
                {
                    type: ConfigType.INT,
                    param_id: "x",
                    default_value: "3"
                },
                {
                    type: ConfigType.FLOAT,
                    param_id: "y",
                    default_value: "0.1"
                },
                {
                    type: ConfigType.BOOL,
                    param_id: "z",
                    default_value: "T"
                },
                {
                    type: ConfigType.BOOL_LIST,
                    param_id: "z list",
                    default_value: "T, F"
                }
            ]
        },
        ]


}
</script>
