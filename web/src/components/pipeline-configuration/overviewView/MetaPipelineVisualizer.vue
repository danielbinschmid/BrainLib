<template>
    <div>
        <div
            v-for="(element, index) in metaNodeNames"
            :key="index"
            class="horizontal-element"
            :id="element"
            :style="{ width: 50 + '%' }"
        >
            <!--
                for each meta node
            -->
            <div class="horizontal-element-inline" :id="element + '-metaNode'">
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
                        class="justify-center">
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

    private cardWidth = 25;

    private vert = true;
    mounted(): void {
        if (this.metaNodeNames.length < 4) {
            this.cardWidth = Math.floor(100 / this.metaNodeNames.length);
        }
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
    display: inline-block;
    min-width: 30%;
}
.horizontal-element .horizontal-element-inline {
    margin-left: 5%;
    margin-right: 5%;
    width: 90%;
    display: inline-block;
}
</style>
