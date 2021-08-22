<template>
    <v-container>
        <div v-if="!detailled_view">
            <pipeline-config-overview 
            :no_configs="no_configs"
            @meta_node_card_clicked="onMetaNodeCardClicked"/>
        </div>
        <div v-if="detailled_view">
            <detailed-config-view 
            :no_configs="no_configs"
            :meta_node_id="current_meta_node_id"
            @goBack="goBack" />
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import PipelineConfigOverview from "../components/pipeline-configuration/PipelineConfigOverview.vue";
import DetailedConfigView from "../components/pipeline-configuration/DetailedConfigView.vue";
@Component({
    name: "Configure",
    components:  {
        PipelineConfigOverview,
        DetailedConfigView
    },
})


export default class Configure extends Vue {
    private meta_node_ids = [
        "Hello1",
        "world2",
        "Hello",
        "Yo"
    ]
    private detailled_view = false; 
    private no_configs = 3;
    private current_meta_node_id = this.meta_node_ids[0];

    onMetaNodeCardClicked(meta_node_id: string, no_configs: number): void {
        this.current_meta_node_id = meta_node_id;
        this.no_configs = no_configs;
        this.detailled_view = true;
        console.log(this.detailled_view);
    }

    goBack(): void {
        this.detailled_view = false;
    }
}
</script>

<style>
</style>