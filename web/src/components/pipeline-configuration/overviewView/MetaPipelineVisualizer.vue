<template>
    <div style="display: flex;">
        <div
            v-for="(element, index) in metaNodeNames"
            :key="index"
            :id="element"
            class="mx-3"
            style="flex: 1 0 0px;"
        >
            <!--
                for each meta node
            -->
            <div :id="element + '-metaNode'">
                <!--
                    meta node card
                -->
                <v-hover v-slot="{ hover }">
                    <v-card
                        outlined
                        class="meta-node"
                        :elevation="hover ? 12 : 2"
                        @click="onMetaNodeCard(element)"
                    >
                        <v-spacer></v-spacer>
                        <v-card-title 
                            class="justify-center"
                        >
                            {{ element }}
                        </v-card-title>
                        <v-spacer></v-spacer>
                    </v-card>
                </v-hover>
            </div>
        </div>
    </div>
</template>


<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";

@Component({
    name: "pipeline-config-overview",
    components: {},
})
export default class MetaPipelineVisualizer extends Vue {
    @Prop()
    metaNodeNames!: string[];

    private vert = true;

    mounted(): void {
        this.$emit(
            "offset-width_",
            document.getElementById(this.metaNodeNames[0] + "-arrow")
        );
        Vue.nextTick(() => {
            this.$emit(
                "offset-width_",
                document.getElementById(this.metaNodeNames[0] + "-arrow")
            );
        });
    }

    onMetaNodeCard(element: string): void {
        this.$emit("metaNodeCardPressed", element);
    }
}
</script>

<style scoped>
.card-text {
    min-width: none;
}
.meta-node {
    margin: auto;
}

.horizontal-element {
    flex: 1 0 0px;
}
</style>
