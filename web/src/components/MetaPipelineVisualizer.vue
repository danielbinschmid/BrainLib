<template>
    <v-container>
        <div id="mmhm">
            <div v-for="(element, index) in meta_node_names" 
                    :key="index" 
                    class="horizontal-element"
                    :id= "element"
            >
            <!--
                for each meta node
            -->

                <!--
                    arrow to next meta node card

                    TODO: what does the m-3 in horizontal-element m-3 exactly
                -->
                <div
                    class="horizontal-element-inline"
                    :id= "element + '-meta_node'"
                >
                <!--
                    meta node card
                -->
                    <v-hover v-slot="{ hover }">
                        <v-card 
                        class="meta-node"
                        :elevation="hover ? 12 : 2"
                        @click="onMetaNodeCard(element)">
                            <v-card-text>
                                {{ element }}
                            </v-card-text>
                        </v-card>
                    </v-hover>
                </div>
                <div
                    class="horizontal-element m-3"
                    :id= "element + '-arrow'"
                    v-if="index != meta_node_names.length - 1"
                >
                    <v-icon>
                        mdi-arrow-right
                    </v-icon>
                </div>
            </div>
        </div>
    </v-container>
    
</template>


<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";

@Component({
    name: "pipeline-config-overview",
    components:  {},
})


export default class MetaPipelineVisualizer extends Vue {
    meta_node_names: string[] = [
        "Hello1",
        "world2",
        "Hello",
        "yo"
    ]

    mounted(): void {
        this.$emit("offset-width_", document.getElementById(this.meta_node_names[0] + '-arrow'));
        Vue.nextTick(() => {
            this.$emit("offset-width_", document.getElementById(this.meta_node_names[0] + '-arrow'));
        })
    }

    onMetaNodeCard(element: string): void {
        console.log("meta node card pressed");
        this.$emit("meta_node_card_pressed", element);
    }
}
</script>

<style>
.meta-node {
    border: 2px solid blue !important;
}

.horizontal-element {
    display: inline-block;
    width: 30%;
}
.horizontal-element .horizontal-element-inline {
    width: 50%;
    display: inline-block;
}
</style>
