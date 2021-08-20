<template>
    <div>
        <v-card @click="fold()"
            class="meta-pipeline-configuration"
            :style="{ height: folded? '200px' : '50px'}">   
            <v-icon class="fold-symbol">
                mdi-arrow-down
            </v-icon>   
            <div class="fold-symbol-bottom">
                <v-icon>
                    mdi-arrow-up
                </v-icon>    
            </div>      
        </v-card>
    </div>
</template>


<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";

@Component({
    name: "meta-pipeline-config",
})
export default class MetaPipelineConfig extends Vue {
    private folded = false
    fold(): void {
        this.folded = !this.folded;
    }

}
</script>

<style>


.meta-pipeline-configuration{
    position: relative;
}

.fold-symbol {
    margin: auto;
    left: 50%;
}
.meta-pipeline-configuration .fold-symbol-bottom {
    position: absolute;
    left: 50%;
    bottom: 0;
}
</style>