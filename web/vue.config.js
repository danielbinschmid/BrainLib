module.exports = {
    transpileDependencies: [
        'vuetify'
    ],
    pages: {
        index: {
            entry: 'src/main.ts',
            template: 'public/index.html',
            filename: 'index.html',
            title: 'BrainLib',
        },
    },
    devServer: {
        proxy: {
            "^/api": {
                target: "http://localhost:8080"
            }
        }
    }
}
